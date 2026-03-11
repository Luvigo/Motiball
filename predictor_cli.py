#!/usr/bin/env python3
"""
Interfaz de línea de comandos interactiva para el predictor de fútbol.

Uso: python3 predictor_cli.py
"""
import sys
import json
from datetime import datetime, timedelta
import requests
from typing import Dict, Any, Optional, List


# Configuración
API_BASE_URL = "http://localhost:8000"


def print_header():
    """Imprime el encabezado del programa."""
    print("\n" + "="*70)
    print(" " * 20 + "⚽ PREDICTOR DE FÚTBOL ⚽")
    print("="*70 + "\n")


def get_upcoming_matches(league_id: int = 39, days_range: int = 14) -> List[Dict[str, Any]]:
    """
    Obtiene partidos próximos de una liga buscando en un rango de fechas.
    
    Args:
        league_id: ID de la liga (39 = Premier League)
        days_range: Rango de días hacia adelante para buscar partidos
        
    Returns:
        Lista de partidos
    """
    all_matches = []
    today = datetime.now()
    date_from = today.strftime("%Y-%m-%d")
    date_to = (today + timedelta(days=days_range - 1)).strftime("%Y-%m-%d")
    
    # Intentar primero con un rango de fechas (más eficiente para Football-Data.org)
    try:
        url = f"{API_BASE_URL}/matches/upcoming"
        params = {
            "league_id": league_id,
            "date": date_from,
            "date_to": date_to
        }
        
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        
        matches = response.json()
        if matches and len(matches) > 0:
            all_matches.extend(matches)
        else:
            # Si el rango no devuelve resultados, intentar día por día
            raise ValueError("No matches in range, trying day by day")
    except Exception:
        # Si falla el rango, intentar día por día (fallback)
        for day_offset in range(days_range):
            try:
                target_date = (today + timedelta(days=day_offset)).strftime("%Y-%m-%d")
                
                url = f"{API_BASE_URL}/matches/upcoming"
                params = {
                    "league_id": league_id,
                    "date": target_date
                }
                
                response = requests.get(url, params=params, timeout=10)
                response.raise_for_status()
                
                matches = response.json()
                if matches and len(matches) > 0:
                    all_matches.extend(matches)
            except Exception:
                # Continuar con la siguiente fecha si hay error
                continue
    
    # Eliminar duplicados basándose en match_id
    seen_ids = set()
    unique_matches = []
    for match in all_matches:
        match_id = match.get("match_id")
        if match_id and match_id not in seen_ids:
            seen_ids.add(match_id)
            unique_matches.append(match)
    
    # Ordenar por fecha
    unique_matches.sort(key=lambda x: x.get("date_utc", ""))
    
    return unique_matches


def show_matches(matches: List[Dict[str, Any]]) -> None:
    """
    Muestra los partidos disponibles de forma numerada.
    
    Args:
        matches: Lista de partidos
    """
    if not matches:
        print("❌ No se encontraron partidos para la fecha seleccionada.")
        return
    
    print(f"\n📋 PARTIDOS DISPONIBLES ({len(matches)} encontrados):\n")
    
    for i, match in enumerate(matches, 1):
        home_team = match.get("home_team_name", "N/A")
        away_team = match.get("away_team_name", "N/A")
        match_date = match.get("date_utc", "")
        
        # Formatear fecha
        try:
            if isinstance(match_date, str):
                dt = datetime.fromisoformat(match_date.replace("Z", "+00:00"))
                date_str = dt.strftime("%d/%m/%Y %H:%M")
            else:
                date_str = str(match_date)
        except:
            date_str = str(match_date)
        
        print(f"   {i}. {home_team:30} vs {away_team:30} ({date_str})")


def get_user_choice(matches: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """
    Pide al usuario que seleccione un partido.
    
    Args:
        matches: Lista de partidos
        
    Returns:
        Partido seleccionado o None
    """
    if not matches:
        return None
    
    while True:
        try:
            choice = input(f"\n👉 Selecciona un partido (1-{len(matches)}) o 'q' para salir: ").strip()
            
            if choice.lower() == 'q':
                return None
            
            choice_num = int(choice)
            if 1 <= choice_num <= len(matches):
                return matches[choice_num - 1]
            else:
                print(f"❌ Por favor, elige un número entre 1 y {len(matches)}")
        except ValueError:
            print("❌ Por favor, ingresa un número válido")
        except KeyboardInterrupt:
            print("\n\n👋 ¡Hasta luego!")
            sys.exit(0)


def predict_match(match: Dict[str, Any]) -> None:
    """
    Hace una predicción para un partido y muestra el resultado.
    
    Args:
        match: Datos del partido
    """
    print("\n" + "="*70)
    print(" " * 25 + "🔮 ANALIZANDO...")
    print("="*70 + "\n")
    
    # Preparar request
    match_date = match.get("date_utc", "")
    if isinstance(match_date, str):
        # Asegurar formato ISO
        try:
            dt = datetime.fromisoformat(match_date.replace("Z", "+00:00"))
            match_date = dt.isoformat()
        except:
            pass
    
    # Obtener league_id del partido (puede ser diferente al seleccionado)
    # Football-Data.org usa IDs diferentes (ej: 2001 para Champions League)
    match_league_id = match.get("league_id")
    
    # Si el league_id del partido no está soportado, intentar usar el mapeo
    from app.utils.api_adapter import get_league_code_from_id
    if match_league_id and not get_league_code_from_id(match_league_id):
        # Si no está en el mapeo, usar el league_id del partido de todas formas
        # El sistema debería manejarlo
        pass
    
    request_data = {
        "home_team_id": match.get("home_team_id"),
        "away_team_id": match.get("away_team_id"),
        "league_id": match_league_id if match_league_id else 39,  # Usar el league_id del partido
        "season": 2024,
        "match_date": match_date
    }
    
    try:
        url = f"{API_BASE_URL}/predictions/predict"
        response = requests.post(url, json=request_data, timeout=30)
        response.raise_for_status()
        
        prediction = response.json()
        
        # Mostrar resultado
        print_prediction_result(prediction, match)
        
    except requests.exceptions.RequestException as e:
        print(f"\n❌ Error al hacer la predicción: {e}")
        if hasattr(e, 'response') and e.response is not None:
            try:
                error_detail = e.response.json()
                detail_msg = error_detail.get('detail', 'Error desconocido')
                print(f"   Detalle: {detail_msg}")
                
                # Si es un error 500, dar más información
                if e.response.status_code == 500:
                    print(f"\n💡 Posibles causas:")
                    print(f"   • El equipo no está en la tabla de posiciones de esa liga")
                    print(f"   • Problema al obtener datos de la API")
                    print(f"   • Revisa los logs del servidor para más detalles")
            except:
                print(f"   Status: {e.response.status_code}")
                if e.response.status_code == 500:
                    print(f"   Error interno del servidor. Revisa los logs.")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        import traceback
        print(f"\nTraceback:")
        traceback.print_exc()


def print_prediction_result(prediction: Dict[str, Any], match: Dict[str, Any]) -> None:
    """
    Imprime el resultado de la predicción de forma legible.
    
    Args:
        prediction: Resultado de la predicción
        match: Datos del partido
    """
    print("\n" + "="*70)
    print(" " * 20 + "⚽ RESULTADO DE LA PREDICCIÓN ⚽")
    print("="*70)
    
    print(f"\n📅 PARTIDO:")
    print(f"   {match.get('home_team_name', 'N/A'):30} vs {match.get('away_team_name', 'N/A')}")
    print(f"   Liga: {match.get('league_name', 'N/A')}")
    
    recommended = prediction.get("recommended_outcome", "UNKNOWN")
    
    print(f"\n🎯 RESULTADO PREDICHO:")
    if recommended == "HOME":
        print(f"   ⭐ VICTORIA LOCAL ({match.get('home_team_name', 'Local')})")
    elif recommended == "AWAY":
        print(f"   ⭐ VICTORIA VISITANTE ({match.get('away_team_name', 'Visitante')})")
    else:
        print(f"   ⭐ EMPATE")
    
    print(f"\n📊 PROBABILIDADES:")
    home_prob = prediction.get("home_win_probability", 0) * 100
    draw_prob = prediction.get("draw_probability", 0) * 100
    away_prob = prediction.get("away_win_probability", 0) * 100
    
    # Crear barras visuales
    home_bar = "█" * int(home_prob / 2)
    draw_bar = "█" * int(draw_prob / 2)
    away_bar = "█" * int(away_prob / 2)
    
    print(f"   Victoria Local:    {home_prob:5.1f}% {home_bar}")
    print(f"   Empate:            {draw_prob:5.1f}% {draw_bar}")
    print(f"   Victoria Visitante: {away_prob:5.1f}% {away_bar}")
    
    print(f"\n💡 EXPLICACIÓN:")
    explanation = prediction.get("explanation", "No disponible")
    # Dividir en líneas si es muy largo
    words = explanation.split()
    line = ""
    for word in words:
        if len(line + word) > 65:
            print(f"   {line}")
            line = word + " "
        else:
            line += word + " "
    if line:
        print(f"   {line}")
    
    if prediction.get("features"):
        print(f"\n🔍 FEATURES UTILIZADAS:")
        features = prediction["features"]
        data_source_home = features.get('data_source_home', 'unknown')
        data_source_away = features.get('data_source_away', 'unknown')
        
        print(f"   Win Rate Local:     {features.get('home_win_rate', 0):.2%} (fuente: {data_source_home})")
        print(f"   Win Rate Visitante: {features.get('away_win_rate', 0):.2%} (fuente: {data_source_away})")
        print(f"   Goles/Partido Local: {features.get('home_goals_for_per_match', 0):.2f}")
        print(f"   Goles/Partido Visitante: {features.get('away_goals_for_per_match', 0):.2f}")
        print(f"   Diferencia Local: {features.get('home_goals_difference_per_match', 0):.2f}")
        print(f"   Diferencia Visitante: {features.get('away_goals_difference_per_match', 0):.2f}")
    
    # Mostrar resumen de apuestas si está disponible
    if prediction.get('betting_summary'):
        betting = prediction['betting_summary']
        print(f"\n🧾 RESUMEN DE APUESTA:")
        
        # Doble oportunidad
        dc_1x = betting.get('double_chance_1x', 0) * 100
        dc_x2 = betting.get('double_chance_x2', 0) * 100
        dc_12 = betting.get('double_chance_12', 0) * 100
        
        # Encontrar el recomendado
        dc_options = [("1X", dc_1x), ("X2", dc_x2), ("12", dc_12)]
        dc_recommended = max(dc_options, key=lambda x: x[1])
        
        print(f"   Doble Oportunidad:")
        print(f"     • 1X (Local o Empate): {dc_1x:.1f}%")
        print(f"     • X2 (Empate o Visitante): {dc_x2:.1f}%")
        print(f"     • 12 (Local o Visitante): {dc_12:.1f}%")
        print(f"     ⭐ Recomendado: {dc_recommended[0]} ({dc_recommended[1]:.1f}%)")
        
        # Over/Under y BTTS (solo si hay datos)
        if betting.get('has_goals_data', False):
            over_25 = betting.get('over_2_5', 0) * 100
            under_25 = betting.get('under_2_5', 0) * 100
            over_15 = betting.get('over_1_5', 0) * 100
            
            print(f"\n   Over/Under:")
            print(f"     • Over 1.5 goles: {over_15:.1f}%")
            print(f"     • Over 2.5 goles: {over_25:.1f}%")
            print(f"     • Under 2.5 goles: {under_25:.1f}%")
            print(f"     ⭐ Recomendado: {'Over 2.5' if over_25 > 50 else 'Under 2.5'} ({max(over_25, under_25):.1f}%)")
            
            btts_yes = betting.get('btts_yes', 0) * 100
            btts_no = betting.get('btts_no', 0) * 100
            print(f"\n   Both Teams To Score (BTTS):")
            print(f"     • Sí: {btts_yes:.1f}%")
            print(f"     • No: {btts_no:.1f}%")
            print(f"     ⭐ Recomendado: {'Sí' if btts_yes > 50 else 'No'} ({max(btts_yes, btts_no):.1f}%)")
        else:
            print(f"\n   ⚠️  Over/Under y BTTS no disponibles (datos de goles insuficientes)")
        
        # Draw No Bet
        dnb_home = betting.get('dnb_home', 0) * 100
        dnb_away = betting.get('dnb_away', 0) * 100
        print(f"\n   Draw No Bet (DNB):")
        print(f"     • Local DNB: {dnb_home:.1f}%")
        print(f"     • Visitante DNB: {dnb_away:.1f}%")
        print(f"     ⭐ Recomendado: {'Local' if dnb_home > 50 else 'Visitante'} ({max(dnb_home, dnb_away):.1f}%)")
    
    print("\n" + "="*70 + "\n")


def select_league() -> int:
    """
    Permite al usuario seleccionar una liga o competición.
    
    Returns:
        ID de la liga seleccionada
    """
    # Mapeo: (league_id, nombre, código_football_data_org)
    leagues = {
        "1": (39, "Premier League", "PL"),
        "2": (140, "La Liga", "PD"),
        "3": (78, "Bundesliga", "BL1"),
        "4": (135, "Serie A", "SA"),
        "5": (61, "Ligue 1", "FL1"),
        "6": (2, "UEFA Champions League", "CL"),
        "7": (3, "UEFA Europa League", "EL"),
        "8": (848, "Copa Libertadores", "CLI"),
        "9": (40, "Championship", "ELC"),
        "10": (88, "Eredivisie", "DED"),
        "11": (94, "Primeira Liga", "PPL"),
    }
    
    print("🏆 SELECCIONA UNA COMPETICIÓN:\n")
    print("   LIGAS NACIONALES:")
    for key in ["1", "2", "3", "4", "5"]:
        if key in leagues:
            _, name, _ = leagues[key]
            print(f"   {key}. {name}")
    
    print("\n   COMPETICIONES INTERNACIONALES:")
    for key in ["6", "7", "8"]:
        if key in leagues:
            _, name, _ = leagues[key]
            print(f"   {key}. {name}")
    
    print("\n   OTRAS LIGAS:")
    for key in ["9", "10", "11"]:
        if key in leagues:
            _, name, _ = leagues[key]
            print(f"   {key}. {name}")
    
    while True:
        choice = input("\n👉 Elige una competición (1-11) o Enter para Premier League: ").strip()
        
        if not choice:
            return 39  # Default
        
        if choice in leagues:
            return leagues[choice][0]
        else:
            print("❌ Por favor, elige un número entre 1 y 11")


def main():
    """Función principal del programa."""
    print_header()
    
    # Verificar que el servidor esté corriendo
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        if response.status_code != 200:
            print("❌ El servidor no está respondiendo correctamente.")
            print(f"   Asegúrate de que esté corriendo en {API_BASE_URL}")
            sys.exit(1)
    except requests.exceptions.RequestException:
        print("❌ No se puede conectar al servidor.")
        print(f"   Asegúrate de que esté corriendo en {API_BASE_URL}")
        print("   Ejecuta: uvicorn app.main:app --reload")
        sys.exit(1)
    
    print("✅ Servidor conectado correctamente\n")
    
    while True:
        try:
            # Seleccionar liga
            league_id = select_league()
            league_name = {
                39: "Premier League",
                140: "La Liga",
                78: "Bundesliga",
                135: "Serie A",
                61: "Ligue 1",
                2: "UEFA Champions League",
                3: "UEFA Europa League",
                848: "Copa Libertadores",
            }.get(league_id, f"Competición {league_id}")
            
            print(f"\n🔍 Buscando partidos de {league_name} (próximos 14 días)...")
            
            # Obtener partidos
            matches = get_upcoming_matches(league_id=league_id, days_range=14)
            
            if not matches:
                print("\n❌ No se encontraron partidos. Intenta con otra liga o fecha.")
                continue
            
            # Mostrar partidos
            show_matches(matches)
            
            # Pedir selección
            selected_match = get_user_choice(matches)
            
            if selected_match is None:
                print("\n👋 ¡Hasta luego!")
                break
            
            # Hacer predicción
            predict_match(selected_match)
            
            # Preguntar si quiere continuar
            continue_choice = input("¿Quieres analizar otro partido? (s/n): ").strip().lower()
            if continue_choice not in ['s', 'si', 'sí', 'y', 'yes']:
                print("\n👋 ¡Hasta luego!")
                break
            
            print("\n" + "-"*70 + "\n")
            
        except KeyboardInterrupt:
            print("\n\n👋 ¡Hasta luego!")
            sys.exit(0)
        except Exception as e:
            print(f"\n❌ Error inesperado: {e}")
            import traceback
            traceback.print_exc()
            break


if __name__ == "__main__":
    main()

