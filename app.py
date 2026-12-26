"""DashboardAero26 : dashboard d'analyse de vols aéronautiques.

Lancement :  streamlit run app.py
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# =====================================================================
# 1) IDENTIFIANTS DE CONNEXION (modifiables ici)
# =====================================================================
USERNAME = "FIRDAOUS EL AMAL"
PASSWORD = "2512"

# =====================================================================
# 2) CONSTANTES : fichier de données, couleurs, aéroports
# =====================================================================
FICHIER_CSV = Path(__file__).parent / "flights_aero.csv"

BLEU_NUIT = "#0B1F3A"
BLEU_CIEL = "#2A78D6"
ORANGE = "#EB6834"
PALETTE = [BLEU_CIEL, ORANGE, "#1BAF7A", "#EDA100", "#4A3AA7", "#E87BA4"]

# Coordonnées (latitude, longitude) des aéroports, reprises du notebook
AEROPORTS = {
    "CMN": (33.3675, -7.5897),
    "RAK": (31.6069, -8.0363),
    "TNG": (35.7269, -5.9169),
    "AGA": (30.3250, -9.4131),
    "ORY": (48.7233, 2.3794),
    "MAD": (40.4722, -3.5608),
    "LHR": (51.4700, -0.4543),
    "IST": (41.2603, 28.7420),
}

# Noms français affichés sur les graphiques
LIBELLES = {
    "date": "Date",
    "airline": "Compagnie",
    "aircraft_type": "Type d'avion",
    "route": "Route",
    "delay_min": "Retard (min)",
    "distance_km": "Distance (km)",
    "duration_min": "Durée (min)",
    "cruise_altitude_ft": "Altitude (ft)",
    "cruise_speed_kts": "Vitesse (kts)",
    "fuel_burn_kg": "Carburant (kg)",
    "co2_kg": "CO₂ (kg)",
    "load_factor": "Load factor",
    "passengers": "Passagers",
}

st.set_page_config(page_title="DashboardAero26", page_icon="✈️", layout="wide")


# =====================================================================
# 3) STYLE (thème + CSS)
# =====================================================================
def appliquer_style():
    """Applique le thème aviation, sans dossier .streamlit."""
    # Thème clair forcé, pour que le rendu soit le même sur tous les PC.
    # (st._config est une fonction interne de Streamlit : c'est pour cela que
    # la version de Streamlit est fixée dans requirements.txt.)
    theme = {
        "theme.base": "light",
        "theme.primaryColor": ORANGE,
        "theme.backgroundColor": "#F4F8FD",
        "theme.secondaryBackgroundColor": "#FFFFFF",
        "theme.textColor": BLEU_NUIT,
    }
    for option, valeur in theme.items():
        st._config.set_option(option, valeur)

    st.markdown(
        f"""
        <style>
        .block-container {{ padding-top: 3.5rem; }}

        /* Bandeau de titre */
        .bandeau {{
            background: linear-gradient(120deg, {BLEU_NUIT} 0%, #123E72 60%, {BLEU_CIEL} 100%);
            border-bottom: 5px solid {ORANGE};
            border-radius: 18px; padding: 1.4rem 2rem; margin-bottom: 1.2rem;
            box-shadow: 0 8px 24px rgba(11,31,58,.25);
        }}
        .bandeau h1 {{ color: white; margin: 0; padding: 0; font-size: 2rem; }}
        .bandeau p {{ color: #CFE4FF; margin: .3rem 0 0 0; }}

        /* Cartes KPI */
        .grille-kpi {{
            display: grid; gap: .9rem; margin-bottom: 1.2rem;
            grid-template-columns: repeat(6, minmax(0, 1fr));
        }}
        @media (max-width: 1200px) {{ .grille-kpi {{ grid-template-columns: repeat(3, 1fr); }} }}
        @media (max-width: 640px)  {{ .grille-kpi {{ grid-template-columns: repeat(2, 1fr); }} }}
        .kpi {{
            border-radius: 16px; padding: 1rem; color: white;
            box-shadow: 0 8px 20px rgba(11,31,58,.22);
        }}
        .kpi.bleu   {{ background: linear-gradient(135deg, {BLEU_NUIT}, #1F5FAE); }}
        .kpi.orange {{ background: linear-gradient(135deg, #A9400F, #E0661F); }}
        .kpi .titre {{ font-size: .85rem; opacity: .9; }}
        .kpi .valeur {{ font-size: 1.65rem; font-weight: 700; white-space: nowrap; }}
        .kpi .detail {{ font-size: .75rem; opacity: .85; }}

        /* Barre latérale bleu nuit */
        [data-testid="stSidebar"] {{ background: linear-gradient(180deg, {BLEU_NUIT}, #12335E); }}
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label {{ color: #EAF3FF; }}
        [data-testid="stSidebar"] button p {{ color: {BLEU_NUIT}; font-weight: 600; }}

        /* Onglets */
        button[data-baseweb="tab"] p, button[role="tab"] p {{ font-size: 1rem; font-weight: 600; }}

        /* Formulaire de connexion */
        [data-testid="stForm"] {{
            background: white; border-radius: 16px; border-top: 5px solid {ORANGE};
            box-shadow: 0 10px 30px rgba(11,31,58,.15);
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def bandeau(titre, sous_titre):
    st.markdown(
        f'<div class="bandeau"><h1>{titre}</h1><p>{sous_titre}</p></div>',
        unsafe_allow_html=True,
    )


# =====================================================================
# 4) PAGE DE CONNEXION
# =====================================================================
def page_connexion():
    _, centre, _ = st.columns([1, 1.4, 1])
    with centre:
        bandeau("✈️ DashboardAero26", "Connectez-vous pour accéder au dashboard aéronautique")

        with st.form("connexion"):
            utilisateur = st.text_input("Nom d'utilisateur")
            mot_de_passe = st.text_input("Mot de passe", type="password")
            valider = st.form_submit_button("Se connecter", type="primary", width="stretch")

        if valider:
            # strip() enlève les espaces tapés par erreur au début ou à la fin
            if utilisateur.strip() == USERNAME and mot_de_passe == PASSWORD:
                st.session_state["connecte"] = True
                st.rerun()
            else:
                st.error("Nom d'utilisateur ou mot de passe incorrect.")


# =====================================================================
# 5) DONNÉES
# =====================================================================
@st.cache_data
def charger_donnees():
    """Lit le CSV une seule fois puis garde le résultat en mémoire."""
    df = pd.read_csv(FICHIER_CSV)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["route"] = df["origin"].astype(str) + " → " + df["destination"].astype(str)
    return df


def filtrer(df):
    """Affiche les filtres dans la barre latérale et renvoie les vols choisis."""
    st.sidebar.header("🎛️ Filtres")

    date_min, date_max = df["date"].min().date(), df["date"].max().date()
    periode = st.sidebar.date_input(
        "Période",
        value=(date_min, date_max),
        min_value=date_min,
        max_value=date_max,
        format="DD/MM/YYYY",
    )

    def choix(titre, colonne):
        options = sorted(df[colonne].dropna().unique())
        return st.sidebar.multiselect(titre, options, default=options)

    compagnies = choix("Compagnies", "airline")
    avions = choix("Types d'avion", "aircraft_type")
    departs = choix("Aéroports de départ", "origin")

    # Pendant que l'utilisatrice choisit, il peut n'y avoir qu'une seule date
    if len(periode) != 2:
        st.info("Choisissez aussi la date de fin dans le filtre « Période ».")
        st.stop()

    masque = (
        df["date"].between(pd.Timestamp(periode[0]), pd.Timestamp(periode[1]))
        & df["airline"].isin(compagnies)
        & df["aircraft_type"].isin(avions)
        & df["origin"].isin(departs)
    )
    return df[masque]


# =====================================================================
# 6) OUTILS D'AFFICHAGE
# =====================================================================
def nombre(valeur, decimales=0):
    """Format français : 12 345,6"""
    texte = f"{valeur:,.{decimales}f}"
    return texte.replace(",", "\u202f").replace(".", ",")


def afficher_kpi(df):
    cartes = [
        ("bleu", "🛫 Nombre de vols", nombre(len(df)), "sur la sélection"),
        ("orange", "⏱️ Retard moyen", f"{nombre(df['delay_min'].mean(), 1)} min", "par vol"),
        ("bleu", "⛽ Carburant moyen", f"{nombre(df['fuel_burn_kg'].mean())} kg", "par vol"),
        ("orange", "🌍 CO₂ total", f"{nombre(df['co2_kg'].sum() / 1000)} t",
         f"{nombre(df['co2_kg'].sum())} kg"),
        ("bleu", "💺 Load factor moyen", f"{nombre(df['load_factor'].mean() * 100, 1)} %",
         "taux de remplissage"),
        ("orange", "👥 Passagers moyens", nombre(df["passengers"].mean()), "par vol"),
    ]
    html = "".join(
        f'<div class="kpi {couleur}"><div class="titre">{titre}</div>'
        f'<div class="valeur">{valeur}</div><div class="detail">{detail}</div></div>'
        for couleur, titre, valeur, detail in cartes
    )
    st.markdown(f'<div class="grille-kpi">{html}</div>', unsafe_allow_html=True)


def tracer(fig, titre, hauteur=430, gauche=70, bas=70):
    """Applique le même style à tous les graphiques puis les affiche."""
    fig.update_layout(
        title=dict(text=titre, x=0.02, font=dict(size=17, color=BLEU_NUIT)),
        height=hauteur,
        margin=dict(l=gauche, r=20, t=60, b=bas),  # place pour les axes
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(color=BLEU_NUIT),
        separators=",\u202f",  # virgule décimale, comme en français
    )
    # theme=None : on garde nos couleurs au lieu de celles de Streamlit
    st.plotly_chart(fig, width="stretch", theme=None)


def couleurs_fixes(df_complet, colonne):
    """Une compagnie (ou un avion) garde la même couleur, même après filtrage."""
    valeurs = sorted(df_complet[colonne].unique())
    return {v: PALETTE[i % len(PALETTE)] for i, v in enumerate(valeurs)}


# =====================================================================
# 7) ONGLETS
# =====================================================================
def onglet_vue_ensemble(df):
    retard_jour = df.groupby("date", as_index=False)["delay_min"].mean()
    fig = px.line(retard_jour, x="date", y="delay_min", labels=LIBELLES, markers=True)
    fig.update_traces(line=dict(color=BLEU_CIEL, width=2), marker=dict(size=5))
    fig.update_yaxes(title="Retard moyen (min)")
    fig.update_xaxes(tickformat="%d/%m/%Y")
    tracer(fig, "Évolution du retard moyen par jour")

    retard_compagnie = (
        df.groupby("airline", as_index=False)["delay_min"]
        .mean()
        .sort_values("delay_min", ascending=False)
    )
    fig = px.bar(retard_compagnie, x="airline", y="delay_min", labels=LIBELLES, text_auto=".1f")
    fig.update_traces(marker_color=BLEU_CIEL)
    fig.update_yaxes(title="Retard moyen (min)")
    tracer(fig, "Retard moyen par compagnie")


def onglet_routes(df):
    top_routes = (
        df["route"].value_counts().head(10)
        .rename_axis("route").reset_index(name="vols")
    )
    gauche, droite = st.columns(2)
    with gauche:
        fig = px.bar(top_routes, x="vols", y="route", orientation="h",
                     labels={**LIBELLES, "vols": "Nombre de vols"}, text_auto=True)
        fig.update_traces(marker_color=BLEU_CIEL)
        fig.update_yaxes(autorange="reversed")  # la route n°1 en haut
        tracer(fig, "Top 10 des routes par nombre de vols", 470, gauche=100)
    with droite:
        top_compagnies = df["airline"].value_counts().head(10).index
        fig = px.box(df[df["airline"].isin(top_compagnies)], x="delay_min", y="airline",
                     labels=LIBELLES)
        fig.update_traces(marker_color=ORANGE)
        fig.update_yaxes(title=None)  # les noms des compagnies suffisent
        tracer(fig, "Distribution des retards par compagnie", 470, gauche=120)

    st.subheader("Nombre de vols par compagnie")
    st.dataframe(
        df["airline"].value_counts().rename_axis("Compagnie").reset_index(name="Nombre de vols"),
        hide_index=True, width="stretch",
    )


def courbe_densite(serie, largeur_barre):
    """Courbe lissée (KDE) sur l'histogramme, comme avec seaborn dans le notebook."""
    # Largeur du lissage (règle de Scott)
    h = serie.std() * len(serie) ** -0.2
    x = pd.Series(range(int(serie.min()), int(serie.max()) + 1), dtype="float64")
    densite = x.apply(lambda v: (2.718281828 ** (-0.5 * ((serie - v) / h) ** 2)).mean())
    densite = densite / (h * (2 * 3.141592654) ** 0.5)
    # On convertit la densité en « nombre de vols » pour avoir la même échelle
    return x, densite * len(serie) * largeur_barre


def onglet_flotte(df, couleurs_avions):
    avions = df["aircraft_type"].value_counts().rename_axis("aircraft_type").reset_index(name="vols")
    gauche, droite = st.columns(2)
    with gauche:
        fig = px.pie(avions, names="aircraft_type", values="vols", hole=0.45,
                     color="aircraft_type", color_discrete_map=couleurs_avions, labels=LIBELLES)
        fig.update_traces(textinfo="label+percent", marker=dict(line=dict(color="white", width=2)))
        tracer(fig, "Répartition des vols par type d'avion")
    with droite:
        retards = df["delay_min"].dropna()
        largeur = 3  # chaque barre couvre 3 minutes
        fig = go.Figure(go.Histogram(
            x=retards, xbins=dict(start=0, end=retards.max() + largeur, size=largeur),
            marker=dict(color=BLEU_CIEL, line=dict(color="white", width=1)), name="Vols",
        ))
        if retards.nunique() > 1:  # la courbe a besoin de valeurs différentes
            x, y = courbe_densite(retards, largeur)
            fig.add_scatter(x=x, y=y, mode="lines", name="Tendance",
                            line=dict(color=ORANGE, width=2))
        fig.update_layout(showlegend=False)
        fig.update_xaxes(title="Retard (min)")
        fig.update_yaxes(title="Nombre de vols")
        tracer(fig, "Distribution des retards")


def onglet_carburant(df, couleurs_compagnies, couleurs_avions):
    gauche, droite = st.columns(2)
    with gauche:
        fig = px.scatter(df, x="distance_km", y="fuel_burn_kg", color="airline",
                         color_discrete_map=couleurs_compagnies, labels=LIBELLES,
                         hover_data=["flight_id", "route"], opacity=0.75)
        tracer(fig, "Distance et consommation de carburant")
    with droite:
        fig = px.scatter(df, x="distance_km", y="co2_kg", color="aircraft_type",
                         color_discrete_map=couleurs_avions, labels=LIBELLES,
                         hover_data=["flight_id", "route"], opacity=0.75)
        tracer(fig, "Distance et émissions de CO₂")

    colonnes = [
        "distance_km", "duration_min", "delay_min", "cruise_altitude_ft",
        "cruise_speed_kts", "fuel_burn_kg", "co2_kg", "load_factor", "passengers",
    ]
    if len(df) < 3:
        st.info("Il faut au moins 3 vols pour calculer les corrélations.")
        return
    correlation = df[colonnes].corr().rename(index=LIBELLES, columns=LIBELLES)
    fig = px.imshow(correlation, text_auto=".2f", zmin=-1, zmax=1, aspect="auto",
                    color_continuous_scale=[BLEU_CIEL, "#F0F0EE", ORANGE])
    tracer(fig, "Matrice de corrélation", 650, gauche=120, bas=80)
    st.caption("Proche de 1 : les deux variables augmentent ensemble. Proche de 0 : pas de lien "
               "linéaire. Proche de -1 : l'une augmente quand l'autre diminue.")


def style_carte(fig):
    fig.update_geos(
        fitbounds="locations", resolution=50,
        showland=True, landcolor="#E8EEF5",
        showocean=True, oceancolor="#CFE4FF",
        showcountries=True, countrycolor="#9DB2CC",
    )


def onglet_carte(df):
    flux = df.groupby(["origin", "destination"]).size().reset_index(name="vols")

    # Pour la carte, on additionne l'aller et le retour (même trait)
    paires = flux.copy()
    paires["liaison"] = [" ↔ ".join(sorted(p)) for p in zip(paires["origin"], paires["destination"])]
    paires = paires.groupby("liaison", as_index=False)["vols"].sum().sort_values("vols")
    maximum = paires["vols"].max()

    fig = go.Figure()
    for ligne in paires.itertuples():
        a, b = ligne.liaison.split(" ↔ ")
        if a not in AEROPORTS or b not in AEROPORTS:
            continue
        force = ligne.vols / maximum  # entre 0 et 1
        fig.add_trace(go.Scattergeo(
            lat=[AEROPORTS[a][0], AEROPORTS[b][0]],
            lon=[AEROPORTS[a][1], AEROPORTS[b][1]],
            mode="lines",
            line=dict(width=0.5 + 4 * force, color=ORANGE),
            opacity=0.25 + 0.6 * force,
            text=f"{ligne.liaison} : {ligne.vols} vols",
            hoverinfo="text",
        ))

    codes = list(AEROPORTS)
    fig.add_trace(go.Scattergeo(
        lat=[AEROPORTS[c][0] for c in codes],
        lon=[AEROPORTS[c][1] for c in codes],
        mode="markers+text", text=codes, textposition="top center",
        textfont=dict(size=13, color=BLEU_NUIT),
        marker=dict(size=11, color=BLEU_NUIT, line=dict(color="white", width=2)),
        hovertext=[
            f"{c} : {(df['origin'] == c).sum()} départs, {(df['destination'] == c).sum()} arrivées"
            for c in codes
        ],
        hoverinfo="text",
    ))
    fig.update_layout(showlegend=False)
    style_carte(fig)
    tracer(fig, "Flux entre les aéroports (trait épais = plus de vols)", 600)

    st.subheader("Top 10 des flux (par sens)")
    st.dataframe(
        flux.sort_values("vols", ascending=False).head(10)
        .rename(columns={"origin": "Départ", "destination": "Arrivée", "vols": "Nombre de vols"}),
        hide_index=True, width="stretch",
    )

    positions = df.dropna(subset=["lat", "lon"])
    fig = px.scatter_geo(positions, lat="lat", lon="lon", hover_name="flight_id",
                         hover_data={"route": True, "lat": False, "lon": False},
                         labels=LIBELLES, opacity=0.6)
    fig.update_traces(marker=dict(color=BLEU_CIEL, size=7))
    style_carte(fig)
    tracer(fig, "Positions géographiques des vols", 550)


def onglet_donnees(df):
    st.subheader(f"Tableau filtré ({len(df)} vols)")
    st.dataframe(
        df, hide_index=True, width="stretch",
        column_config={"date": st.column_config.DateColumn("date", format="DD/MM/YYYY")},
    )

    # Séparateur « ; » et virgule décimale : s'ouvre directement dans Excel en français
    csv = df.to_csv(index=False, sep=";", decimal=",", date_format="%d/%m/%Y")
    st.download_button(
        "⬇️ Télécharger en CSV",
        data=csv.encode("utf-8-sig"),
        file_name="vols_filtres.csv",
        mime="text/csv",
        type="primary",
    )

    with st.expander("Résumé des données (dimensions, types, valeurs manquantes, statistiques)"):
        st.write(f"Dimensions : {df.shape[0]} lignes × {df.shape[1]} colonnes")
        c1, c2, c3 = st.columns(3)
        c1.metric("Compagnies", df["airline"].nunique())
        c2.metric("Types d'avions", df["aircraft_type"].nunique())
        c3.metric("Aéroports de départ", df["origin"].nunique())
        st.write("**Colonnes**")
        st.dataframe(
            pd.DataFrame({
                "Colonne": df.columns,
                "Type": df.dtypes.astype(str).values,
                "Valeurs non nulles": df.notna().sum().values,
                "Valeurs manquantes": df.isna().sum().values,
            }),
            hide_index=True, width="stretch",
        )
        st.write("**Statistiques descriptives**")
        st.dataframe(df.select_dtypes("number").describe().T, width="stretch")


# =====================================================================
# 8) PROGRAMME PRINCIPAL
# =====================================================================
def main():
    appliquer_style()

    # Tant que l'on n'est pas connecté, on n'affiche que la page de connexion
    if not st.session_state.get("connecte", False):
        page_connexion()
        st.stop()

    st.sidebar.markdown(f"👩‍✈️ Connectée : **{USERNAME}**")
    if st.sidebar.button("Se déconnecter", width="stretch"):
        st.session_state.clear()
        st.rerun()

    if not FICHIER_CSV.exists():
        st.error("Fichier flights_aero.csv introuvable : placez-le à côté de app.py.")
        st.stop()

    df_complet = charger_donnees()
    df = filtrer(df_complet)

    bandeau("✈️ DashboardAero26", "Analyse des vols : retards, routes, flotte, carburant et CO₂")

    if df.empty:
        st.warning("Aucun vol ne correspond aux filtres. Élargissez votre sélection.")
        st.stop()

    afficher_kpi(df)

    couleurs_compagnies = couleurs_fixes(df_complet, "airline")
    couleurs_avions = couleurs_fixes(df_complet, "aircraft_type")

    onglets = st.tabs([
        "📊 Vue d'ensemble", "🧭 Routes & compagnies", "🛩️ Flotte",
        "⛽ Carburant & CO₂", "🗺️ Carte des flux", "📋 Données",
    ])
    with onglets[0]:
        onglet_vue_ensemble(df)
    with onglets[1]:
        onglet_routes(df)
    with onglets[2]:
        onglet_flotte(df, couleurs_avions)
    with onglets[3]:
        onglet_carburant(df, couleurs_compagnies, couleurs_avions)
    with onglets[4]:
        onglet_carte(df)
    with onglets[5]:
        onglet_donnees(df)


main()
