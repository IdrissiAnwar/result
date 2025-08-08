import os
from tkinter import filedialog, messagebox
from fpdf import FPDF
import openpyxl
import pandas as pd
import re
from datetime import datetime


class SafePDF(FPDF):
    """Classe PDF avec gestion des caractères spéciaux"""
    
    def sanitize_text(self, text):
        """Nettoie le texte pour éviter les erreurs d'encodage"""
        if not text:
            return ""
        
        # Conversion en string si nécessaire
        text = str(text)
        
        # Remplacements des caractères spéciaux
        replacements = {
            'é': 'e', 'è': 'e', 'ê': 'e', 'ë': 'e',
            'à': 'a', 'â': 'a', 'ä': 'a', 'á': 'a',
            'ù': 'u', 'û': 'u', 'ü': 'u', 'ú': 'u',
            'ï': 'i', 'î': 'i', 'í': 'i', 'ì': 'i',
            'ô': 'o', 'ö': 'o', 'ó': 'o', 'ò': 'o',
            'ç': 'c', 'ñ': 'n',
            'É': 'E', 'È': 'E', 'Ê': 'E', 'Ë': 'E',
            'À': 'A', 'Â': 'A', 'Ä': 'A', 'Á': 'A',
            'Ù': 'U', 'Û': 'U', 'Ü': 'U', 'Ú': 'U',
            'Ï': 'I', 'Î': 'I', 'Í': 'I', 'Ì': 'I',
            'Ô': 'O', 'Ö': 'O', 'Ó': 'O', 'Ò': 'O',
            'Ç': 'C', 'Ñ': 'N'
        }
        
        for char, replacement in replacements.items():
            text = text.replace(char, replacement)
            
        # Supprimer les caractères non-ASCII restants
        text = ''.join(char for char in text if ord(char) < 128)
        
        return text


def exporter_salles_pdf():
    """
    Fonction de compatibilité - utilise maintenant exporter_salles
    """
    try:
        from db.database import connect_db
        
        # Récupération des salles depuis la DB
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT nom_salle, capacite, adresse FROM salle ORDER BY nom_salle")
        salles_data = cursor.fetchall()
        conn.close()
        
        if not salles_data:
            return "Aucune salle à exporter."
        
        # Export PDF uniquement
        return exporter_pdf(salles_data, "salles")
        
    except Exception as e:
        return f"Erreur lors de l'export : {e}"


def importer_salles_excel(path, return_data=False):
    """
    Importe les salles depuis un fichier Excel (.xlsx).
    return_data : si True, renvoie aussi la liste des salles extraites.
    """
    salles = []
    try:
        # Vérification de l'existence du fichier
        if not os.path.exists(path):
            error_msg = f"Le fichier {path} n'existe pas."
            return (error_msg, []) if return_data else error_msg
            
        wb = openpyxl.load_workbook(path)
        sheet = wb.active
        
        # Vérification qu'il y a des données
        if sheet.max_row < 2:
            error_msg = "Le fichier Excel ne contient pas de données (au moins 2 lignes requises)."
            return (error_msg, []) if return_data else error_msg
            
        for row in sheet.iter_rows(min_row=2, values_only=True):
            if len(row) < 3:
                continue  # Ignorer les lignes incomplètes
            nom, capacite, adresse = row[:3]  # Prendre seulement les 3 premières colonnes
            if nom and capacite and adresse:
                try:
                    # Validation de la capacité
                    capacite = int(capacite) if isinstance(capacite, (int, float, str)) else None
                    if capacite and capacite > 0:
                        salles.append((str(nom), capacite, str(adresse)))
                except (ValueError, TypeError):
                    continue  # Ignorer les lignes avec capacité invalide
                    
        success_msg = f"Importation réussie : {len(salles)} salle(s) importée(s)."
        return (success_msg, salles) if return_data else success_msg
        
    except Exception as e:
        error_msg = f"Erreur lors de l'import : {e}"
        return (error_msg, []) if return_data else error_msg


def exporter_salles(salles, nom_concours="export"):
    """
    Propose à l'utilisateur le choix d'exporter en PDF ou Excel.
    salles : liste de tuples (nom_salle, capacite, adresse)
    nom_concours : utilisé dans le nom du fichier exporté.
    Retourne le chemin du fichier créé ou un message d'erreur.
    """
    try:
        # Vérification des données
        if not salles:
            return "Aucune salle à exporter."
            
        # 🔧 AMÉLIORATION : Gestion du nom du concours
        nom_fichier = str(nom_concours).replace(" ", "_").replace("/", "_") if nom_concours else "export"
        
        choix = messagebox.askquestion(
            "Choix export",
            "Choisissez le format d'export:\n\nOui = PDF\nNon = Excel",
            icon='question'
        )

        if choix == 'yes':
            return exporter_pdf(salles, nom_fichier)
        else:
            return exporter_excel(salles, nom_fichier)
            
    except Exception as e:
        return f"Erreur lors du choix d'export : {e}"


def exporter_pdf(salles, nom_concours):
    """
    Exporte les salles en format PDF
    """
    try:
        # Conversion des données en liste de tuples si nécessaire
        if not salles:
            return "Aucune salle à exporter."
        
        # S'assurer que salles est itérable
        if not hasattr(salles, '__iter__'):
            return "Format de données invalide pour l'export PDF."
            
        pdf = SafePDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)

        # Titre
        titre = f"Liste des salles pour le concours : {nom_concours}"
        titre_safe = pdf.sanitize_text(titre)
        pdf.cell(0, 10, titre_safe, ln=True, align='C')
        pdf.ln(10)

        # Données des salles
        for i, salle in enumerate(salles, start=1):
            try:
                # Gestion des différents formats de données
                if isinstance(salle, (tuple, list)) and len(salle) >= 3:
                    nom, capacite, adresse = salle[:3]
                else:
                    continue  # Ignore les entrées mal formatées
                
                ligne = f"{i}. Salle: {nom} | Capacite: {capacite} | Adresse: {adresse}"
                ligne_safe = pdf.sanitize_text(ligne)
                pdf.multi_cell(0, 10, ligne_safe)
                
            except Exception as e:
                print(f"Erreur sur la ligne {i}: {e}")
                continue

        # Dialogue de sauvegarde
        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("Fichier PDF", "*.pdf")],
            initialfile=f"salles_{nom_concours}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        )
        
        if file_path:
            pdf.output(file_path)
            return file_path
        else:
            return "Export annulé."
            
    except Exception as e:
        return f"Erreur export PDF : {e}"


def exporter_excel(salles, nom_concours):
    """
    Exporte les salles en format Excel
    """
    try:
        # Vérification des données
        if not salles:
            return "Aucune salle à exporter."
        
        # S'assurer que salles est itérable
        if not hasattr(salles, '__iter__'):
            return "Format de données invalide pour l'export Excel."
            
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Salles"

        # En-têtes
        headers = ["Nom de la salle", "Capacité", "Adresse"]
        ws.append(headers)

        # Données
        for salle in salles:
            try:
                if isinstance(salle, (tuple, list)) and len(salle) >= 3:
                    nom, capacite, adresse = salle[:3]
                    ws.append([str(nom), int(capacite), str(adresse)])
                else:
                    continue  # Ignore les entrées mal formatées
            except Exception as e:
                print(f"Erreur sur une entrée: {e}")
                continue

        # Dialogue de sauvegarde
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Fichier Excel", "*.xlsx")],
            initialfile=f"salles_{nom_concours}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        )
        
        if file_path:
            wb.save(file_path)
            return file_path
        else:
            return "Export annulé."
            
    except Exception as e:
        return f"Erreur export Excel : {e}"


def importer_candidats_excel(path, return_data=False):
    """
    🔧 FONCTION CORRIGÉE - Importe les candidats depuis un fichier Excel
    """
    try:
        # Vérification de l'existence du fichier
        if not os.path.exists(path):
            error_msg = f"Le fichier {path} n'existe pas."
            return (error_msg, []) if return_data else error_msg
        
        # 🔧 CORRECTION : Gestion robuste des fichiers Excel
        try:
            df = pd.read_excel(path, engine='openpyxl')
        except Exception as e:
            error_msg = f"Impossible de lire le fichier Excel : {e}"
            return (error_msg, []) if return_data else error_msg
        
        # Vérification que le DataFrame n'est pas vide
        if df.empty:
            error_msg = "Le fichier Excel est vide."
            return (error_msg, []) if return_data else error_msg
        
        # 🔧 AMÉLIORATION : Mapping flexible des colonnes
        colonnes_possibles = {
            'username': ['username', 'nom', 'nom_utilisateur', 'user', 'prenom', 'name'],
            'N_Tel': ['N_Tel', 'telephone', 'tel', 'phone', 'mobile', 'gsm'],
            'categorie': ['categorie', 'category', 'cat', 'type', 'classification'],
            'cin': ['cin', 'id', 'carte_identite', 'cni', 'passport'],
            'email': ['email', 'mail', 'e-mail', 'e_mail', 'adresse_email']
        }
        
        # Normaliser les noms de colonnes
        df.columns = df.columns.str.lower().str.strip()
        
        # Mapper les colonnes du fichier aux colonnes attendues
        colonnes_mappees = {}
        colonnes_df = df.columns.tolist()
        
        for col_standard, variantes in colonnes_possibles.items():
            colonne_trouvee = None
            for variante in variantes:
                if variante.lower() in colonnes_df:
                    colonne_trouvee = variante.lower()
                    break
            
            if colonne_trouvee:
                colonnes_mappees[col_standard] = colonne_trouvee
        
        # Vérifier qu'on a au moins les colonnes essentielles
        colonnes_essentielles = ['username', 'N_Tel', 'cin', 'email']
        colonnes_manquantes = [col for col in colonnes_essentielles if col not in colonnes_mappees]
        
        if colonnes_manquantes:
            error_msg = f"Colonnes essentielles manquantes : {', '.join(colonnes_manquantes)}\n"
            error_msg += f"Colonnes disponibles : {', '.join(colonnes_df)}"
            return (error_msg, []) if return_data else error_msg

        # 🔧 EXTRACTION et nettoyage des données
        candidats = []
        
        for index, row in df.iterrows():
            try:
                # Extraire les données avec valeurs par défaut
                username = str(row.get(colonnes_mappees.get('username', ''), '')).strip()
                tel = str(row.get(colonnes_mappees.get('N_Tel', ''), '')).strip()
                categorie = str(row.get(colonnes_mappees.get('categorie', ''), '') or '').strip()
                cin = str(row.get(colonnes_mappees.get('cin', ''), '')).strip()
                email = str(row.get(colonnes_mappees.get('email', ''), '')).strip()
                
                # Validation des champs obligatoires
                if not all([username, tel, cin, email]):
                    continue  # Ignorer les lignes incomplètes
                
                # Validation du format email
                if not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
                    continue  # Ignorer les emails invalides
                
                # Nettoyer la catégorie (peut être vide)
                if categorie in ['nan', 'None', '']:
                    categorie = None
                
                candidats.append((username, tel, categorie, cin, email))
                
            except Exception as e:
                print(f"Erreur ligne {index}: {e}")
                continue
        
        if not candidats:
            error_msg = "Aucun candidat valide trouvé dans le fichier."
            return (error_msg, []) if return_data else error_msg
        
        success_msg = f"Import réussi : {len(candidats)} candidat(s) validé(s)."
        return (success_msg, candidats) if return_data else success_msg
        
    except Exception as e:
        error_msg = f"Erreur import Excel candidats : {e}"
        return (error_msg, []) if return_data else error_msg


def exporter_candidats_pdf(candidats, nom_concours=None):
    """
    🔧 FONCTION CORRIGÉE - Exporte les candidats en format PDF
    """
    try:
        # Vérification et normalisation des données
        if not candidats:
            return "Aucun candidat à exporter."
        
        # S'assurer que candidats est itérable
        if not hasattr(candidats, '__iter__'):
            return "Format de données invalide pour l'export PDF."
        
        # 🔧 VALIDATION des données d'entrée
        candidats_valides = []
        for candidat in candidats:
            if isinstance(candidat, (tuple, list)) and len(candidat) >= 4:
                candidats_valides.append(candidat)
        
        if not candidats_valides:
            return "Aucun candidat valide à exporter."
            
        # Dialogue de sauvegarde
        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("Fichiers PDF", "*.pdf")],
            initialfile=f"Candidats_{nom_concours or 'export'}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        )
        if not file_path:
            return "Export annulé."

        # Création du PDF
        pdf = SafePDF()
        pdf.add_page()
        pdf.set_font("Arial", size=10)
            
        # Titre
        title = f"Liste des Candidats - {nom_concours}" if nom_concours else "Liste des Candidats"
        title_safe = pdf.sanitize_text(title)
        pdf.cell(0, 15, title_safe, ln=True, align='C')
        pdf.ln(5)
        
        # Date d'export
        date_str = f"Export realise le : {datetime.now().strftime('%d/%m/%Y a %H:%M')}"
        date_safe = pdf.sanitize_text(date_str)
        pdf.cell(0, 10, date_safe, ln=True, align='C')
        pdf.ln(10)
        
        # Total candidats
        total_str = f"Nombre total de candidats : {len(candidats_valides)}"
        total_safe = pdf.sanitize_text(total_str)
        pdf.cell(0, 10, total_safe, ln=True)
        pdf.ln(10)

        # En-têtes de colonnes
        pdf.set_font("Arial", "B", 9)
        headers = ["#", "Nom", "Telephone", "Categorie", "CIN", "Email"]
        col_widths = [10, 35, 25, 35, 25, 60]
        
        for i, (header, width) in enumerate(zip(headers, col_widths)):
            pdf.cell(width, 8, header, 1, 0, 'C')
        pdf.ln()
        
        # Données des candidats
        pdf.set_font("Arial", size=8)
        
        for i, candidat in enumerate(candidats_valides, start=1):
            try:
                # Extraction sécurisée des données
                if len(candidat) >= 5:
                    username, tel, categorie, cin, email = candidat[:5]
                else:
                    username, tel, cin, email = candidat[:4]
                    categorie = ""
                
                # Nettoyage et troncature des données
                data = [
                    str(i),
                    pdf.sanitize_text(str(username))[:20],
                    pdf.sanitize_text(str(tel))[:15],
                    pdf.sanitize_text(str(categorie or ""))[:20],
                    pdf.sanitize_text(str(cin))[:15],
                    pdf.sanitize_text(str(email))[:35]
                ]
                
                # Vérifier si on a besoin d'une nouvelle page
                if pdf.get_y() > 270:
                    pdf.add_page()
                    # Redessiner les en-têtes
                    pdf.set_font("Arial", "B", 9)
                    for header, width in zip(headers, col_widths):
                        pdf.cell(width, 8, header, 1, 0, 'C')
                    pdf.ln()
                    pdf.set_font("Arial", size=8)
                
                # Écrire la ligne
                for j, (value, width) in enumerate(zip(data, col_widths)):
                    pdf.cell(width, 6, value, 1, 0, 'L' if j > 0 else 'C')
                pdf.ln()
                
            except Exception as e:
                print(f"Erreur sur candidat {i}: {e}")
                continue

        # Sauvegarde
        pdf.output(file_path)
        return file_path
            
    except Exception as e:
        return f"Erreur export PDF candidats : {e}"


def exporter_candidats_excel(candidats, nom_concours=None):
    """
    🔧 FONCTION CORRIGÉE - Exporte les candidats en format Excel
    """
    try:
        # Vérification des données
        if not candidats:
            return "Aucun candidat à exporter."
        
        # S'assurer que candidats est itérable
        if not hasattr(candidats, '__iter__'):
            return "Format de données invalide pour l'export Excel."
        
        # 🔧 VALIDATION des données d'entrée
        candidats_valides = []
        for candidat in candidats:
            if isinstance(candidat, (tuple, list)) and len(candidat) >= 4:
                candidats_valides.append(candidat)
        
        if not candidats_valides:
            return "Aucun candidat valide à exporter."
            
        # Dialogue de sauvegarde
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Fichiers Excel", "*.xlsx")],
            initialfile=f"Candidats_{nom_concours or 'export'}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        )
        if not file_path:
            return "Export annulé."
        
        # Création du classeur Excel
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Candidats"
        
        # Informations d'en-tête
        ws.append([f"Liste des Candidats - {nom_concours}" if nom_concours else "Liste des Candidats"])
        ws.append([f"Export réalisé le : {datetime.now().strftime('%d/%m/%Y à %H:%M')}"])
        ws.append([f"Nombre total de candidats : {len(candidats_valides)}"])
        ws.append([])  # Ligne vide
        
        # En-têtes des colonnes
        headers = ["Nom d'utilisateur", "Téléphone", "Catégorie", "CIN", "Email"]
        ws.append(headers)
        
        # Style pour les en-têtes
        from openpyxl.styles import Font, PatternFill, Alignment
        
        header_font = Font(bold=True)
        header_fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
        
        for col_num, cell in enumerate(ws[5], 1):  # Ligne 5 = en-têtes
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center')
        
        # Données des candidats
        for candidat in candidats_valides:
            try:
                # Extraction sécurisée des données
                if len(candidat) >= 5:
                    username, tel, categorie, cin, email = candidat[:5]
                else:
                    username, tel, cin, email = candidat[:4]
                    categorie = ""
                
                # Nettoyer les données
                row_data = [
                    str(username) if username else "",
                    str(tel) if tel else "",
                    str(categorie) if categorie else "",
                    str(cin) if cin else "",
                    str(email) if email else ""
                ]
                
                ws.append(row_data)
                
            except Exception as e:
                print(f"Erreur sur un candidat: {e}")
                continue
        
        # Ajuster la largeur des colonnes
        column_widths = [25, 15, 30, 15, 35]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = width
        
        # Sauvegarde
        wb.save(file_path)
        return file_path
        
    except Exception as e:
        return f"Erreur export Excel candidats : {e}"


# 🔧 FONCTIONS DE COMPATIBILITÉ SUPPLÉMENTAIRES

def sanitize_text_for_pdf(text):
    """
    Fonction utilitaire pour nettoyer le texte pour FPDF
    (utilisée par les anciennes versions du code)
    """
    pdf = SafePDF()
    return pdf.sanitize_text(text)


def validate_email(email):
    """Valide le format d'un email"""
    if not email:
        return False
    return bool(re.match(r'^[^@]+@[^@]+\.[^@]+$', email))


def get_safe_filename(base_name, extension=""):
    """Génère un nom de fichier sûr avec timestamp"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    safe_name = re.sub(r'[^\w\-_\.]', '_', base_name)
    return f"{safe_name}_{timestamp}{extension}"


# 🔧 CONSTANTES UTILES

SUPPORTED_EXCEL_EXTENSIONS = ['.xlsx', '.xls']
SUPPORTED_PDF_EXTENSIONS = ['.pdf']

# Colonnes attendues pour l'import de candidats
CANDIDATS_COLUMNS_MAPPING = {
    'username': ['username', 'nom', 'nom_utilisateur', 'user', 'prenom', 'name'],
    'N_Tel': ['N_Tel', 'telephone', 'tel', 'phone', 'mobile', 'gsm'],
    'categorie': ['categorie', 'category', 'cat', 'type', 'classification'],
    'cin': ['cin', 'id', 'carte_identite', 'cni', 'passport'],
    'email': ['email', 'mail', 'e-mail', 'e_mail', 'adresse_email']
}

# Colonnes attendues pour l'import de salles
SALLES_COLUMNS_MAPPING = {
    'nom_salle': ['nom_salle', 'nom', 'salle', 'name'],
    'capacite': ['capacite', 'capacity', 'places', 'nb_places'],
    'adresse': ['adresse', 'address', 'localisation', 'lieu']
}