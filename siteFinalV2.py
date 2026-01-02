import pandas as pd
import streamlit as st 
from sklearn.neighbors import NearestNeighbors
from streamlit_option_menu import option_menu
from streamlit_authenticator import Authenticate
import plotly.express as px
import requests

#-------------------------------
#UI DESIGN (VISUEL)
#-------------------------------

#side bar plus grand
st.markdown(
    """
    <style>
        section[data-testid="stSidebar"] {
            width: 350px !important;
        }
    </style>
    """,
    unsafe_allow_html=True
)


# Visuel carte film
st.markdown(
    """
    <style>
    .film-card {
        margin-bottom: 60px;  /* espace vertical entre cartes */
        margin-left: 10px;    /* espace horizontal gauche */
        margin-right: 10px;   /* espace horizontal droite */
        background-color:#262730e;
        padding:16px;
        border-radius:12px;
        box-shadow:0 4px 10px rgba(0,0,0,0.2);
    }
    .film-card img {
        width:100%;
        border-radius:8px;
        margin-bottom:8px;
    }
    .film-card .titre {
        font-size:18px;
        font-weight:600;
        color:white;
    }
    .film-card .infos {
        font-size:13px;
        color:#9CA3AF;
        margin-bottom:6px;
    }
    .film-card .genres {
        font-size:12px;
        color:#D1D5DB;
    }
    </style>
    """,
    unsafe_allow_html=True
)


#-------------------------------
# CHARGEMENT DES CSV + IMAGES
#-------------------------------

df = pd.read_csv('/Users/fayca/Desktop/ENVfinal/df_film_ML.csv')
df = df.drop_duplicates()
df2 = pd.read_csv("/Users/fayca/Desktop/ENVfinal/film_V2 (1).csv")
df_users = pd.read_csv("id_connexion_quetes.csv")




st.image("/Users/fayca/Desktop/ENVfinal/wildfix_blanc_rouge.png", use_container_width=True)

#-------------------------------------------
# CRÉATION DE LA CONNEXION ET DES ROLES
#-------------------------------------------

#1) Id
lesDonneesDesComptes = {"usernames": {}}
for _, row in df_users.iterrows():
    lesDonneesDesComptes["usernames"][row["usernames"]] = {
        "name": row["name"],
        "password": row["password"],
        "email": row["email"],
        "failed_login_attemps": row['failed_login_attemps'],
        "logged_in": row ['logged_in'],
        "role": row["role"],
    }

#2) Création de l’authenticator
authenticator = Authenticate(
    lesDonneesDesComptes,
    "cookie_name",
    "cookie_key",
    30,
)

# 3) Affichage du formulaire login 
authenticator.login(key="login")


#-------------------------------------------
# FONCTION AFFICHAGE FILMS
#-------------------------------------------
def informationFilm():

 #1) La select box   
    choix = st.selectbox("Qu'elle film aimer vous ? ",
             df.Titre)

#2) Intégration du Machine Learning

    # Colonnes caractéristiques
    cols_features = df.drop(columns=['Titre']).columns
    # Création et ajustement du modèle NearestNeighbors
    model = NearestNeighbors(n_neighbors=6, metric='cosine')
    # On l'etraine pour la recherche
    model.fit(df[cols_features])
    # Choix film _ test
    film_nom = choix
    # Récupérer la ligne du film choisi (Avatar)
    ligne_film = df[df['Titre'] == film_nom][cols_features]
    # Trouver les k voisins les plus proches
    distances, indices = model.kneighbors(ligne_film)
    # Extraire les films correspondants
    voisins = df.iloc[indices[0]]
    # Enlever le film choisi
    voisins = voisins[voisins['Titre'] != film_nom]
    # Ajouter au dictionnaire avec les caractéristiques pertinentes
    reco = voisins[['Titre']]
    
#3) Affichage des recommandations    
    cols = st.columns(3)

    for i, titre in enumerate(reco['Titre']):
        response = requests.get(
            "https://www.omdbapi.com/",
            params={"apikey": "e8f3aba1", "t": titre}
        ).json()

        titre_api = response.get("Title", titre)
        image = response.get("Poster")
        description = response.get("Plot", "Description indisponible")
        note = response.get("imdbRating")
        annee = response.get("Year")

        with cols[i % 3]:
            st.markdown(
                f"""
                <div class="film-card">
                    <div class="titre">{titre_api}</div>
                    {"<img src='" + image + "'>" if image and image != "N/A" else ""}
                    <div class="infos">{annee or ""} • ⭐ {note or "N/A"}/10</div>
                    <div class="genres">{description}</div>
                </div>
                """,
                unsafe_allow_html=True
            )
#-------------------------------------------
# FONCTION DATAVISUALISATION
#-------------------------------------------

def Dataviz():
        
    
#1) Chargement et nettoyage des données
    df_film = pd.read_csv("film_V2.csv")

    # Conversion des dates et extraction de l'année
    df_film['Date'] = pd.to_datetime(df_film['Date'], errors='coerce')
    df_film['Annee'] = df_film['Date'].dt.year

    # Explosion des colonnes multi-valeurs pour analyses
    df_film['Acteurs'] = df_film['Acteurs'].str.split(',')
    df_film['Scenariste'] = df_film['Scenariste'].str.split(',')
    df_film['Producteur'] = df_film['Producteur'].str.split(',')
    df_film['Genre'] = df_film['Genre'].str.split(',')

    # Supprimer les espaces autour des noms
    df_film['Acteurs'] = df_film['Acteurs'].apply(lambda lst: [x.strip() for x in lst])
    df_film['Scenariste'] = df_film['Scenariste'].apply(lambda lst: [x.strip() for x in lst])
    df_film['Producteur'] = df_film['Producteur'].apply(lambda lst: [x.strip() for x in lst])
    df_film['Genre'] = df_film['Genre'].apply(lambda lst: [x.strip() for x in lst])







#2) Menu : Sélection de l'analyse
    
    st.title("Dashboard Films")

    analyses = st.multiselect(
        "Choisissez les visualisations à afficher :",
        [
            "Top Acteurs",
            "Top Scenaristes",
            "Top Producteurs",
            "Top Genres",
            "Distribution Genre",
            "Durée Moyenne par Année",
            "Corrélation Numérique",
            "Budget vs CA",
            "Note vs CA"
        ]
    )

#3) Les graphiques

    # -----------------------------
    # Top Acteurs
    # -----------------------------
    if "Top Acteurs" in analyses:
        st.subheader("Top Acteurs par nombre de films")
        acteurs_nombre_films = df_film['Acteurs'].explode().value_counts()
        df_acteurs_nombre_films = acteurs_nombre_films.reset_index()
        df_acteurs_nombre_films.columns = ['Acteur', 'Nombre_films']
        Top_acteurs = st.slider("Nombre de top acteurs à afficher", min_value=5, max_value=50, value=20)
        df_top_acteurs = df_acteurs_nombre_films.head(Top_acteurs)

        fig_acteurs = px.bar(
            df_top_acteurs, x='Acteur', y='Nombre_films',
            color_discrete_sequence=['#bf1111'],
            labels={'Acteur': 'ACTEURS', 'Nombre_films': 'NOMBRE DE FILMS'}
        )
        fig_acteurs.update_layout(xaxis_tickangle=-45, plot_bgcolor='#f2f2f2')
        st.plotly_chart(fig_acteurs, use_container_width=True)

    # -----------------------------
    # Top Scenaristes
    # -----------------------------
    if "Top Scenaristes" in analyses:
        st.subheader("Top Scenaristes par nombre de films")
        scenariste_nombre_films = df_film['Scenariste'].explode().value_counts()
        df_scenariste = scenariste_nombre_films.reset_index()
        df_scenariste.columns = ['Scenariste', 'Nombre_films']
        df_scenariste = df_scenariste[df_scenariste["Scenariste"] != "Inconnu"]
        Top_scenaristes = st.slider("Nombre de top scenaristes à afficher", 1, 20, 5)
        df_top_scenaristes = df_scenariste.head(Top_scenaristes)

        fig_scenaristes = px.bar(
            df_top_scenaristes, x='Scenariste', y='Nombre_films',
            color_discrete_sequence=['#bf1111'],
            labels={'Scenariste': 'SCENARISTES', 'Nombre_films': 'NOMBRE DE FILMS'}
        )
        fig_scenaristes.update_layout(xaxis_tickangle=0, plot_bgcolor='#f2f2f2')
        st.plotly_chart(fig_scenaristes, use_container_width=True)

    # -----------------------------
    # Top Producteurs
    # -----------------------------
    if "Top Producteurs" in analyses:
        st.subheader("Top Producteurs par nombre de films")
        producteur_nombre_films = df_film['Producteur'].explode().value_counts()
        df_producteur = producteur_nombre_films.reset_index()
        df_producteur.columns = ['Producteur', 'Nombre_films']
        Top_producteurs = st.slider("Nombre de top producteurs à afficher", 1, 20, 5)
        df_top_producteurs = df_producteur.head(Top_producteurs)

        fig_producteurs = px.bar(
            df_top_producteurs, x='Producteur', y='Nombre_films',
            color_discrete_sequence=['#bf1111'],
            labels={'Producteur': 'PRODUCTEURS', 'Nombre_films': 'NOMBRE DE FILMS'}
        )
        fig_producteurs.update_layout(xaxis_tickangle=0, plot_bgcolor='#f2f2f2')
        st.plotly_chart(fig_producteurs, use_container_width=True)

    # -----------------------------
    # Top Genres
    # -----------------------------
    if "Top Genres" in analyses:
        st.subheader("Top Genres par nombre de films")
        genre_count = df_film['Genre'].explode().value_counts()
        df_genre = genre_count.reset_index()
        df_genre.columns = ['Genre', 'Nombre_films_genre']
        Top_genres = st.slider("Nombre de top genres à afficher", 5, 20, 10)
        df_top_genres = df_genre.head(Top_genres)

        fig_genres = px.bar(
            df_top_genres, x='Genre', y='Nombre_films_genre',
            color_discrete_sequence=['#d92b3a'],
            labels={'Genre': 'GENRE', 'Nombre_films_genre': 'NOMBRE DE FILMS'}
        )
        fig_genres.update_layout(xaxis_tickangle=0, plot_bgcolor='#f2f2f2')
        st.plotly_chart(fig_genres, use_container_width=True)

    # -----------------------------
    # Distribution Genre (Treemap)
    # -----------------------------
    if "Distribution Genre" in analyses:
        st.subheader("Distribution des films par Genre")
        genre_count = df_film['Genre'].explode().value_counts()
        df_genre = genre_count.reset_index()
        df_genre.columns = ['Genre', 'Nombre_films_genre']

        fig_treemap = px.treemap(
            df_genre,
            path=['Genre'],
            values='Nombre_films_genre',
            color='Nombre_films_genre',
            color_continuous_scale='Reds'
        )
        fig_treemap.update_layout(margin=dict(t=50, l=25, r=25, b=25))
        st.plotly_chart(fig_treemap, use_container_width=True)

    # -----------------------------
    # Durée Moyenne par Année
    # -----------------------------
    if "Durée Moyenne par Année" in analyses:
        st.subheader("Évolution de la durée moyenne des films par année")
        df_duree_annee = df_film.groupby('Annee')['Duree'].mean().reset_index()
        fig_duree = px.line(
            df_duree_annee, x='Annee', y='Duree', markers=True,
            labels={'Annee': 'ANNÉES', 'Duree': 'Durée moyenne (min)'},
            color_discrete_sequence=['#182540']
        )
        fig_duree.update_layout(plot_bgcolor="#f2f2f2")
        st.plotly_chart(fig_duree, use_container_width=True)

    # -----------------------------
    # Corrélation Numérique
    # -----------------------------
    if "Corrélation Numérique" in analyses:
        st.subheader("Matrice de corrélation des colonnes numériques")
        df_num = df_film.select_dtypes(include='number')
        corr = df_num.corr()
        fig_corr = px.imshow(
            corr, text_auto=True,
            color_continuous_midpoint=0,
            color_continuous_scale=['#d92b3a', '#182540']
        )
        fig_corr.update_layout(plot_bgcolor="#f2f2f2", paper_bgcolor="#f2f2f2", title_x=0.5)
        st.plotly_chart(fig_corr, use_container_width=True)

    # -----------------------------
    # Budget vs CA
    # -----------------------------
    if "Budget vs CA" in analyses:
        st.subheader("Budget vs Chiffre d'affaire")
        fig_budget_ca = px.scatter(
            df_film, x="CA", y="Budget",
            labels={'CA': "Chiffre d'affaire", 'Budget': 'Budget'},
            color_discrete_sequence=['#d92b3a']
        )
        fig_budget_ca.update_layout(plot_bgcolor='#f2f2f2')
        st.plotly_chart(fig_budget_ca, use_container_width=True)
        corr_bc = df_film["CA"].corr(df_film["Budget"])
        st.write(f"Corrélation Budget - CA : {corr_bc:.3f}")

    # -----------------------------
    # Note vs CA
    # -----------------------------
    if "Note vs CA" in analyses:
        st.subheader("Note vs Chiffre d'affaire")
        fig_note_ca = px.scatter(
            df_film, x="Note", y="CA",
            labels={'CA': "Chiffre d'affaire", 'Note': 'Note'},
            color_discrete_sequence=['#d92b3a']
        )
        fig_note_ca.update_layout(plot_bgcolor='#f2f2f2')
        st.plotly_chart(fig_note_ca, use_container_width=True)
        corr_nc = df_film["Note"].corr(df_film["CA"])
        st.write(f"Corrélation Note - CA : {corr_nc:.3f}")


#-------------------------------------------
# SCENARIO APRÈS CONNEXION
#-------------------------------------------


if st.session_state.get("authentication_status"):
    username = st.session_state.get("username")
    name = lesDonneesDesComptes["usernames"][username]["name"]
    role = lesDonneesDesComptes["usernames"][username]["role"]
    st.session_state['role'] = role

    # Si c'est un utilisateur
    if role == "utilisateur":
        informationFilm()
        with st.sidebar:
            st.title(f"Bienvenue {name}")
            authenticator.logout("Déconnexion")

    # Si c'est un administrateur
    elif role == "administrateur":
        with st.sidebar:
            st.title("Bienvenue boss")
            menu = option_menu(
                menu_title=None,
                options=["Recommandation", "Dashboard"],
                orientation="vertical",
                styles={
                    "container": {"padding": "0!important", "background-color": "#111827"},
                    "icon": {"display": "none"},
                    "nav-link": {"font-size": "16px", "text-align": "left", "margin": "0px", "color": "#E5E7EB", "--hover-color": "#1F2937"},
                    "nav-link-selected": {"background-color": "#bf1111", "color": "white", "font-weight": "600"},
                }
            )
            authenticator.logout("Déconnexion")

        if menu == "Recommandation":
            informationFilm()
        elif menu == "Dashboard":
            Dataviz()
else:
    st.markdown(
        """
        <div style="
            background-color: rgba(64, 3, 14, 0.5);  /* #40030e avec 50% de transparence */
            padding: 20px;
            border-radius: 10px;
            color: white;
            font-weight: light;
            text-align: center;
        ">
            Veuillez vous connecter pour accéder à l'application.
        </div>
        """,
        unsafe_allow_html=True
    )