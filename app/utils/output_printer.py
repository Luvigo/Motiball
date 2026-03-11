"""
Utilidades para imprimir predicciones y análisis en la terminal.
"""
from typing import Dict, Any
from datetime import datetime


def print_prediction_result(prediction: Dict[str, Any], request: Dict[str, Any]) -> None:
    """
    Imprime el resultado de una predicción en la terminal de forma legible.
    
    Args:
        prediction: Resultado de la predicción
        request: Datos del partido
    """
    print("\n" + "="*70)
    print(" " * 20 + "⚽ PREDICCIÓN DE PARTIDO ⚽")
    print("="*70)
    
    print(f"\n📅 Partido:")
    print(f"   Equipo Local:   {request.get('home_team_id', 'N/A')}")
    print(f"   Equipo Visitante: {request.get('away_team_id', 'N/A')}")
    print(f"   Liga:           {request.get('league_id', 'N/A')}")
    print(f"   Temporada:      {request.get('season', 'N/A')}")
    print(f"   Fecha:          {request.get('match_date', 'N/A')}")
    
    print(f"\n🎯 RESULTADO PREDICHO:")
    recommended = prediction.get('recommended_outcome', 'UNKNOWN')
    if recommended == "HOME":
        print(f"   ⭐ VICTORIA LOCAL")
    elif recommended == "AWAY":
        print(f"   ⭐ VICTORIA VISITANTE")
    else:
        print(f"   ⭐ EMPATE")
    
    print(f"\n📊 PROBABILIDADES:")
    home_prob = prediction.get('home_win_probability', 0) * 100
    draw_prob = prediction.get('draw_probability', 0) * 100
    away_prob = prediction.get('away_win_probability', 0) * 100
    
    print(f"   Victoria Local:    {home_prob:.1f}% {'█' * int(home_prob/2)}")
    print(f"   Empate:            {draw_prob:.1f}% {'█' * int(draw_prob/2)}")
    print(f"   Victoria Visitante: {away_prob:.1f}% {'█' * int(away_prob/2)}")
    
    print(f"\n💡 EXPLICACIÓN:")
    explanation = prediction.get('explanation', 'No disponible')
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
    
    if prediction.get('features'):
        print(f"\n🔍 FEATURES UTILIZADAS:")
        features = prediction['features']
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


def print_analysis(title: str, data: Dict[str, Any]) -> None:
    """
    Imprime un análisis en la terminal.
    
    Args:
        title: Título del análisis
        data: Datos a mostrar
    """
    print("\n" + "="*70)
    print(f" " * (35 - len(title)//2) + f"📊 {title}")
    print("="*70)
    
    for key, value in data.items():
        if isinstance(value, dict):
            print(f"\n{key}:")
            for sub_key, sub_value in value.items():
                print(f"   {sub_key}: {sub_value}")
        else:
            print(f"   {key}: {value}")
    
    print("="*70 + "\n")

