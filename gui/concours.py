import customtkinter
from tkinter import messagebox, simpledialog
from tkcalendar import DateEntry
import tkinter as tk
from tkinter import ttk
from db.database import connect_db
from datetime import datetime, date, time
import getpass
import os
import re

def afficher_concours(contenu_frame, current_admin=None):
    """Interface moderne pour la gestion des concours avec calendrier et recherche/tri"""

    # Clear existing content
    for widget in contenu_frame.winfo_children():
        widget.destroy()

    # Configuration des sous-catégories
    sous_categories = {
        "Technicien": ["Technicien 4e grade", "Technicien 3e grade"],
        "Administrateur": ["3e grade (Licence)", "2e grade (Master)"],
        "Ingénieur": ["Ingénieur 1er grade"],
        "Cadre de gestion et d'encadrement": ["Cadre de gestion et d'encadrement A", "Cadre de gestion et d'encadrement B"]
    }

    # Variables
    id_modif = []
    etablissements = []
    specialites = []
    date_widgets = {}

    # === FONCTIONS ADMINISTRATEUR ===

    def get_current_admin():
        """🔑 Récupère le nom de l'administrateur (priorité session login)"""
        if current_admin and current_admin.strip():
            return current_admin.strip()
        
        admin_from_session = get_admin_from_active_session()
        if admin_from_session:
            return admin_from_session
        
        admin_from_db = get_admin_from_database()
        if admin_from_db:
            return admin_from_db
        
        system_user = get_system_username()
        if system_user:
            return system_user
        
        admin_name = simpledialog.askstring(
            "👤 Identification Administrateur",
            "Aucune session active trouvée.\nEntrez votre nom d'administrateur :",
            initialvalue=""
        )
        
        if admin_name and admin_name.strip():
            return admin_name.strip()
        
        return "Administrateur"

    def get_admin_from_active_session():
        """🔍 Récupère l'admin depuis la session active du login"""
        try:
            conn = connect_db()
            if conn is None:
                return None
                
            cursor = conn.cursor()
            
            try:
                cursor.execute("""
                    SELECT nom_admin FROM sessions_admin 
                    WHERE statut = 'actif' 
                    AND date_connexion > DATE_SUB(NOW(), INTERVAL 24 HOUR)
                    ORDER BY date_connexion DESC 
                    LIMIT 1
                """)
                result = cursor.fetchone()
                if result:
                    conn.close()
                    return result[0]
            except:
                pass
            
            conn.close()
            return None
            
        except Exception:
            return None

    def get_admin_from_database():
        """🔍 Récupère l'admin depuis la BD si une session existe"""
        try:
            conn = connect_db()
            if conn is None:
                return None
                
            cursor = conn.cursor()
            
            try:
                cursor.execute("""
                    SELECT nom_admin FROM sessions_admin 
                    WHERE statut = 'actif' 
                    ORDER BY date_connexion DESC 
                    LIMIT 1
                """)
                result = cursor.fetchone()
                if result:
                    conn.close()
                    return result[0]
            except:
                pass
            
            try:
                cursor.execute("""
                    SELECT nom_admin FROM admins 
                    WHERE derniere_connexion = (
                        SELECT MAX(derniere_connexion) FROM admins
                    )
                    LIMIT 1
                """)
                result = cursor.fetchone()
                if result:
                    conn.close()
                    return result[0]
            except:
                pass
            
            try:
                cursor.execute("""
                    SELECT nom_utilisateur FROM utilisateurs 
                    WHERE type_compte = 'admin' AND statut = 'actif'
                    ORDER BY id_utilisateur DESC 
                    LIMIT 1
                """)
                result = cursor.fetchone()
                if result:
                    conn.close()
                    return result[0]
            except:
                pass
            
            conn.close()
            return None
            
        except Exception:
            return None

    def get_system_username():
        """🖥 Récupère le nom d'utilisateur système avec plusieurs méthodes"""
        methods = [
            lambda: getpass.getuser(),
            lambda: os.getenv('USERNAME'),
            lambda: os.getenv('USER'),
            lambda: os.getenv('LOGNAME'),
            lambda: os.path.expanduser('~').split(os.sep)[-1]
        ]
        
        for method in methods:
            try:
                username = method()
                if username and username.strip() and username.lower() not in ['none', 'null', '']:
                    return username.strip()
            except:
                continue
        
        return None

    def demander_nom_admin_si_necessaire():
        """🔄 Récupère le nom d'admin une seule fois"""
        if not hasattr(demander_nom_admin_si_necessaire, 'admin_actuel'):
            demander_nom_admin_si_necessaire.admin_actuel = get_current_admin()
        
        return demander_nom_admin_si_necessaire.admin_actuel

    # === FONCTIONS UTILITAIRES ===
    
    def verifier_structure_bd():
        """🔍 Vérifie la structure de votre base de données"""
        try:
            conn = connect_db()
            if conn is None:
                return {"error": "Connexion impossible"}
                
            cursor = conn.cursor()
            cursor.execute("DESCRIBE concours")
            columns = cursor.fetchall()
            
            available_columns = [col[0] for col in columns]
            
            structure = {
                "columns": available_columns,
                "has_specialite": "specialite" in available_columns,
                "has_id_specialite": "id_specialite" in available_columns,
                "has_created_by": "created_by" in available_columns,
                "has_updated_by": "updated_by" in available_columns,
                "has_created_time": "created_time" in available_columns,
                "has_updated_at": "updated_at" in available_columns,
                "has_heure_ecrit": "heure_ecrit" in available_columns,
                "has_heure_oral": "heure_oral" in available_columns
            }
            
            conn.close()
            return structure
            
        except Exception as e:
            return {"error": str(e)}

    def charger_etablissements():
        """Charge la liste des établissements depuis votre BD"""
        try:
            conn = connect_db()
            if conn is None:
                messagebox.showerror("❌ Erreur", "Impossible de se connecter à la base de données")
                return []
                
            cursor = conn.cursor()
            cursor.execute("SELECT id_etablissement, nom_etablissement FROM etablissements ORDER BY nom_etablissement")
            etablissements_data = cursor.fetchall()
            conn.close()
            
            etablissements.clear()
            etablissements_names = []
            for etab in etablissements_data:
                etablissements.append({"id": etab[0], "nom": etab[1]})
                etablissements_names.append(etab[1])
            
            return etablissements_names
        except Exception as e:
            messagebox.showerror("❌ Erreur", f"Erreur lors du chargement des établissements : {str(e)}")
            return []

    def charger_specialites():
        """✨ Charge les spécialités selon votre structure BD"""
        try:
            conn = connect_db()
            if conn is None:
                return ["Informatique", "Génie Civil", "Électrotechnique"]
                
            cursor = conn.cursor()
            
            specialites_data = []
            
            try:
                cursor.execute("SELECT nom_specialite FROM specialite ORDER BY nom_specialite")
                specialites_data = cursor.fetchall()
            except:
                try:
                    cursor.execute("SELECT nom_specialite FROM specialites ORDER BY nom_specialite")
                    specialites_data = cursor.fetchall()
                except:
                    try:
                        cursor.execute("SELECT libelle_specialite FROM specialite ORDER BY libelle_specialite")
                        specialites_data = cursor.fetchall()
                    except:
                        conn.close()
                        return ["Informatique", "Génie Civil", "Électrotechnique", "Mécanique", "Chimie"]
            
            conn.close()
            
            specialites.clear()
            specialites_names = []
            for spec in specialites_data:
                specialites.append(spec[0])
                specialites_names.append(spec[0])
            
            return specialites_names if specialites_names else ["Informatique", "Génie Civil", "Électrotechnique"]
            
        except Exception as e:
            return ["Informatique", "Génie Civil", "Électrotechnique", "Mécanique", "Chimie"]

    def ajouter_nouvelle_specialite():
        """🎯 Permet d'ajouter une nouvelle spécialité"""
        nouvelle_spec = simpledialog.askstring(
            "🎯 Nouvelle Spécialité",
            "Entrez le nom de la nouvelle spécialité :",
            initialvalue=""
        )
        
        if nouvelle_spec and nouvelle_spec.strip():
            nouvelle_spec = nouvelle_spec.strip()
            try:
                conn = connect_db()
                if conn is None:
                    messagebox.showerror("❌ Erreur", "Impossible de se connecter à la base de données")
                    return
                    
                cursor = conn.cursor()
                
                try:
                    cursor.execute("INSERT INTO specialite (nom_specialite) VALUES (%s)", (nouvelle_spec,))
                except:
                    try:
                        cursor.execute("INSERT INTO specialites (nom_specialite) VALUES (%s)", (nouvelle_spec,))
                    except:
                        cursor.execute("""
                            CREATE TABLE IF NOT EXISTS specialite (
                                id_specialite INT AUTO_INCREMENT PRIMARY KEY,
                                nom_specialite VARCHAR(255) NOT NULL UNIQUE
                            )
                        """)
                        cursor.execute("INSERT INTO specialite (nom_specialite) VALUES (%s)", (nouvelle_spec,))
                
                conn.commit()
                conn.close()
                
                specialites_names = charger_specialites()
                specialite_combobox.configure(values=["🎯 Sélectionner une spécialité..."] + specialites_names + ["➕ Ajouter nouvelle..."])
                specialite_combobox.set(nouvelle_spec)
                
                messagebox.showinfo("✅ Succès", f"Spécialité '{nouvelle_spec}' ajoutée avec succès!")
                
            except Exception as e:
                if "Duplicate entry" in str(e) or "UNIQUE constraint" in str(e):
                    messagebox.showerror("❌ Erreur", "Cette spécialité existe déjà!")
                else:
                    messagebox.showerror("❌ Erreur", f"Erreur lors de l'ajout : {str(e)}")

    def gerer_selection_specialite(choice=None):
        """🎯 Gère la sélection de spécialité"""
        selection = specialite_combobox.get()
        
        if selection == "➕ Ajouter nouvelle...":
            ajouter_nouvelle_specialite()
        elif selection == "🎯 Sélectionner une spécialité...":
            pass

    def ajuster_taille_description(event=None):
        """✨ Ajuste dynamiquement la taille du widget de description"""
        try:
            contenu = desc_textbox.get("1.0", "end-1c")
            lignes = contenu.count('\n') + 1
            hauteur_necessaire = max(3, min(10, lignes + 1))
            nouvelle_hauteur = hauteur_necessaire * 25
            
            if desc_textbox.cget("height") != nouvelle_hauteur:
                desc_textbox.configure(height=nouvelle_hauteur)
                if lignes > 8:
                    desc_textbox.see("end")
        except Exception:
            pass

    def get_etablissement_id(nom_etablissement):
        """Retourne l'ID de l'établissement à partir de son nom"""
        for etab in etablissements:
            if etab["nom"] == nom_etablissement:
                return etab["id"]
        return None

    def mettre_a_jour_sous_categorie(choice=None):
        """Met à jour les sous-catégories selon la catégorie sélectionnée"""
        selection = categorie_combobox.get()
        sous_combobox.configure(values=sous_categories.get(selection, []))
        if sous_categories.get(selection):
            sous_combobox.set(sous_categories[selection][0])    


    def gerer_affichage_dates(choice=None):
        """🔄 Gère l'affichage des champs de dates ET HEURES avec sélecteurs intégrés"""
        type_concours = type_combobox.get()
        
        # Nettoyer les anciens widgets
        for widget in date_widgets.values():
            if hasattr(widget, 'pack_forget'):
                widget.pack_forget()
        
        if 'date_frame' not in date_widgets:
            date_widgets['date_frame'] = customtkinter.CTkFrame(fields_frame, fg_color="transparent")
        
        date_frame = date_widgets['date_frame']
        date_frame.pack(fill="x", pady=5, after=type_row)
        
        for widget in date_frame.winfo_children():
            widget.destroy()
        
        dates_container = customtkinter.CTkFrame(date_frame, fg_color="transparent")
        dates_container.pack(fill="x")
        
        if type_concours == "Écrit":
            # Section Écrit
            ecrit_section = customtkinter.CTkFrame(dates_container, fg_color=("lightblue", "gray30"), corner_radius=10)
            ecrit_section.pack(fill="x", pady=5)
            
            customtkinter.CTkLabel(
                ecrit_section,
                text="📝 Écrit",
                font=("Arial", 14, "bold"),
                text_color=("blue", "lightblue")
            ).pack(pady=(10, 5))
            
            # Container principal pour écrit
            ecrit_container = customtkinter.CTkFrame(ecrit_section, fg_color="transparent")
            ecrit_container.pack(fill="x", padx=15, pady=(0, 15))
            
            # Ligne 1: Entrées date et heure
            input_row = customtkinter.CTkFrame(ecrit_container, fg_color="transparent")
            input_row.pack(fill="x", pady=(0, 10))
            
            date_widgets['entry_date_ecrit'] = customtkinter.CTkEntry(
                input_row,
                placeholder_text="📅 Date Écrit (YYYY-MM-DD)",
                font=("Arial", 13),
                height=40,
                width=200,
                corner_radius=8
            )
            date_widgets['entry_date_ecrit'].pack(side="left", padx=(0, 15))
            
            date_widgets['entry_heure_ecrit'] = customtkinter.CTkEntry(
                input_row,
                placeholder_text="🕐 Heure (HH:MM)",
                font=("Arial", 13),
                height=40,
                width=150,
                corner_radius=8
            )
            date_widgets['entry_heure_ecrit'].pack(side="left")
            
            # Ligne 2: Sélecteurs intégrés
            selectors_row = customtkinter.CTkFrame(ecrit_container, fg_color="transparent")
            selectors_row.pack(fill="x")
            
            # Sélecteur de date
            date_selector_frame = customtkinter.CTkFrame(selectors_row, fg_color=("white", "gray20"), corner_radius=8)
            date_selector_frame.pack(side="left", padx=(0, 15), fill="both", expand=True)
            
            customtkinter.CTkLabel(
                date_selector_frame,
                text="📅 Calendrier",
                font=("Arial", 12, "bold")
            ).pack(pady=(5, 0))
            
            # Frame pour le calendrier
            cal_frame = tk.Frame(date_selector_frame, bg="white")
            cal_frame.pack(pady=5)
            
            date_widgets['cal_ecrit'] = DateEntry(
                cal_frame,
                width=12,
                background='blue',
                foreground='white',
                borderwidth=1,
                date_pattern='yyyy-mm-dd',
                font=('Arial', 10)
            )
            date_widgets['cal_ecrit'].pack()
            
            # Bouton appliquer date
            customtkinter.CTkButton(
                date_selector_frame,
                text="✅ Appliquer Date",
                font=("Arial", 11),
                height=25,
                width=120,
                fg_color=("blue", "darkblue"),
                command=lambda: appliquer_date_ecrit()
            ).pack(pady=5)
            
            # Sélecteur d'heure
            heure_selector_frame = customtkinter.CTkFrame(selectors_row, fg_color=("white", "gray20"), corner_radius=8)
            heure_selector_frame.pack(side="left", fill="both", expand=True)
            
            customtkinter.CTkLabel(
                heure_selector_frame,
                text="🕐 Heure",
                font=("Arial", 12, "bold")
            ).pack(pady=(5, 0))
            
            # Sélecteurs heure/minute
            time_frame = customtkinter.CTkFrame(heure_selector_frame, fg_color="transparent")
            time_frame.pack(pady=5)
            
            date_widgets['heure_ecrit_var'] = customtkinter.StringVar(value="08")
            date_widgets['minute_ecrit_var'] = customtkinter.StringVar(value="00")
            
            heure_combo = customtkinter.CTkComboBox(
                time_frame,
                values=[f"{h:02d}" for h in range(24)],
                variable=date_widgets['heure_ecrit_var'],
                width=60,
                height=30,
                font=("Arial", 11)
            )
            heure_combo.pack(side="left", padx=(0, 5))
            
            customtkinter.CTkLabel(time_frame, text=":", font=("Arial", 12, "bold")).pack(side="left")
            
            minute_combo = customtkinter.CTkComboBox(
                time_frame,
                values=[f"{m:02d}" for m in range(0, 60, 5)],
                variable=date_widgets['minute_ecrit_var'],
                width=60,
                height=30,
                font=("Arial", 11)
            )
            minute_combo.pack(side="left", padx=(5, 0))
            
            # Bouton appliquer heure
            customtkinter.CTkButton(
                heure_selector_frame,
                text="✅ Appliquer Heure",
                font=("Arial", 11),
                height=25,
                width=120,
                fg_color=("orange", "darkorange"),
                command=lambda: appliquer_heure_ecrit()
            ).pack(pady=5)
            
        elif type_concours == "Oral":
            # Section Oral (même structure)
            oral_section = customtkinter.CTkFrame(dates_container, fg_color=("lightgreen", "gray30"), corner_radius=10)
            oral_section.pack(fill="x", pady=5)
            
            customtkinter.CTkLabel(
                oral_section,
                text="🎤 Oral",
                font=("Arial", 14, "bold"),
                text_color=("green", "lightgreen")
            ).pack(pady=(10, 5))
            
            # Container principal pour oral
            oral_container = customtkinter.CTkFrame(oral_section, fg_color="transparent")
            oral_container.pack(fill="x", padx=15, pady=(0, 15))
            
            # Ligne 1: Entrées
            input_row = customtkinter.CTkFrame(oral_container, fg_color="transparent")
            input_row.pack(fill="x", pady=(0, 10))
            
            date_widgets['entry_date_oral'] = customtkinter.CTkEntry(
                input_row,
                placeholder_text="📅 Date Oral (YYYY-MM-DD)",
                font=("Arial", 13),
                height=40,
                width=200,
                corner_radius=8
            )
            date_widgets['entry_date_oral'].pack(side="left", padx=(0, 15))
            
            date_widgets['entry_heure_oral'] = customtkinter.CTkEntry(
                input_row,
                placeholder_text="🕐 Heure (HH:MM)",
                font=("Arial", 13),
                height=40,
                width=150,
                corner_radius=8
            )
            date_widgets['entry_heure_oral'].pack(side="left")
            
            # Ligne 2: Sélecteurs
            selectors_row = customtkinter.CTkFrame(oral_container, fg_color="transparent")
            selectors_row.pack(fill="x")
            
            # Calendrier oral
            date_selector_frame = customtkinter.CTkFrame(selectors_row, fg_color=("white", "gray20"), corner_radius=8)
            date_selector_frame.pack(side="left", padx=(0, 15), fill="both", expand=True)
            
            customtkinter.CTkLabel(
                date_selector_frame,
                text="📅 Calendrier",
                font=("Arial", 12, "bold")
            ).pack(pady=(5, 0))
            
            cal_frame = tk.Frame(date_selector_frame, bg="white")
            cal_frame.pack(pady=5)
            
            date_widgets['cal_oral'] = DateEntry(
                cal_frame,
                width=12,
                background='green',
                foreground='white',
                borderwidth=1,
                date_pattern='yyyy-mm-dd',
                font=('Arial', 10)
            )
            date_widgets['cal_oral'].pack()
            
            customtkinter.CTkButton(
                date_selector_frame,
                text="✅ Appliquer Date",
                font=("Arial", 11),
                height=25,
                width=120,
                fg_color=("green", "darkgreen"),
                command=lambda: appliquer_date_oral()
            ).pack(pady=5)
            
            # Sélecteur heure oral
            heure_selector_frame = customtkinter.CTkFrame(selectors_row, fg_color=("white", "gray20"), corner_radius=8)
            heure_selector_frame.pack(side="left", fill="both", expand=True)
            
            customtkinter.CTkLabel(
                heure_selector_frame,
                text="🕐 Heure",
                font=("Arial", 12, "bold")
            ).pack(pady=(5, 0))
            
            time_frame = customtkinter.CTkFrame(heure_selector_frame, fg_color="transparent")
            time_frame.pack(pady=5)
            
            date_widgets['heure_oral_var'] = customtkinter.StringVar(value="14")
            date_widgets['minute_oral_var'] = customtkinter.StringVar(value="00")
            
            heure_combo = customtkinter.CTkComboBox(
                time_frame,
                values=[f"{h:02d}" for h in range(24)],
                variable=date_widgets['heure_oral_var'],
                width=60,
                height=30,
                font=("Arial", 11)
            )
            heure_combo.pack(side="left", padx=(0, 5))
            
            customtkinter.CTkLabel(time_frame, text=":", font=("Arial", 12, "bold")).pack(side="left")
            
            minute_combo = customtkinter.CTkComboBox(
                time_frame,
                values=[f"{m:02d}" for m in range(0, 60, 5)],
                variable=date_widgets['minute_oral_var'],
                width=60,
                height=30,
                font=("Arial", 11)
            )
            minute_combo.pack(side="left", padx=(5, 0))
            
            customtkinter.CTkButton(
                heure_selector_frame,
                text="✅ Appliquer Heure",
                font=("Arial", 11),
                height=25,
                width=120,
                fg_color=("orange", "darkorange"),
                command=lambda: appliquer_heure_oral()
            ).pack(pady=5)
            
        elif type_concours == "Écrit + Oral":
            # Deux colonnes côte à côte
            columns_frame = customtkinter.CTkFrame(dates_container, fg_color="transparent")
            columns_frame.pack(fill="x")
            
            # Colonne Écrit
            ecrit_column = customtkinter.CTkFrame(columns_frame, fg_color=("lightblue", "gray30"), corner_radius=10)
            ecrit_column.pack(side="left", fill="both", expand=True, padx=(0, 10))
            
            customtkinter.CTkLabel(
                ecrit_column,
                text="📝 Écrit",
                font=("Arial", 13, "bold"),
                text_color=("blue", "lightblue")
            ).pack(pady=(8, 5))
            
            # Entrées écrit
            ecrit_inputs = customtkinter.CTkFrame(ecrit_column, fg_color="transparent")
            ecrit_inputs.pack(padx=10, pady=(0, 10))
            
            date_widgets['entry_date_ecrit'] = customtkinter.CTkEntry(
                ecrit_inputs,
                placeholder_text="📅 Date",
                font=("Arial", 11),
                height=35,
                width=140,
                corner_radius=6
            )
            date_widgets['entry_date_ecrit'].pack(pady=(0, 5))
            
            date_widgets['entry_heure_ecrit'] = customtkinter.CTkEntry(
                ecrit_inputs,
                placeholder_text="🕐 Heure",
                font=("Arial", 11),
                height=35,
                width=140,
                corner_radius=6
            )
            date_widgets['entry_heure_ecrit'].pack()
            
            # Sélecteurs écrit (compacts)
            cal_frame = tk.Frame(ecrit_column, bg="lightblue")
            cal_frame.pack(pady=5)
            
            date_widgets['cal_ecrit'] = DateEntry(
                cal_frame,
                width=10,
                background='blue',
                foreground='white',
                borderwidth=1,
                date_pattern='yyyy-mm-dd',
                font=('Arial', 9)
            )
            date_widgets['cal_ecrit'].pack()
            
            # Sélecteur heure compact
            time_compact = customtkinter.CTkFrame(ecrit_column, fg_color="transparent")
            time_compact.pack(pady=5)
            
            date_widgets['heure_ecrit_var'] = customtkinter.StringVar(value="08")
            date_widgets['minute_ecrit_var'] = customtkinter.StringVar(value="00")
            
            heure_row = customtkinter.CTkFrame(time_compact, fg_color="transparent")
            heure_row.pack()
            
            customtkinter.CTkComboBox(
                heure_row,
                values=[f"{h:02d}" for h in range(24)],
                variable=date_widgets['heure_ecrit_var'],
                width=50,
                height=25,
                font=("Arial", 10)
            ).pack(side="left")
            
            customtkinter.CTkLabel(heure_row, text=":", font=("Arial", 10)).pack(side="left", padx=2)
            
            customtkinter.CTkComboBox(
                heure_row,
                values=[f"{m:02d}" for m in range(0, 60, 15)],
                variable=date_widgets['minute_ecrit_var'],
                width=50,
                height=25,
                font=("Arial", 10)
            ).pack(side="left")
            
            # Boutons écrit
            btn_frame_ecrit = customtkinter.CTkFrame(ecrit_column, fg_color="transparent")
            btn_frame_ecrit.pack(pady=8)
            
            customtkinter.CTkButton(
                btn_frame_ecrit,
                text="📅",
                width=30,
                height=25,
                font=("Arial", 10),
                fg_color=("blue", "darkblue"),
                command=lambda: appliquer_date_ecrit()
            ).pack(side="left", padx=(0, 5))
            
            customtkinter.CTkButton(
                btn_frame_ecrit,
                text="🕐",
                width=30,
                height=25,
                font=("Arial", 10),
                fg_color=("orange", "darkorange"),
                command=lambda: appliquer_heure_ecrit()
            ).pack(side="left")
            
            # Colonne Oral (même structure)
            oral_column = customtkinter.CTkFrame(columns_frame, fg_color=("lightgreen", "gray30"), corner_radius=10)
            oral_column.pack(side="left", fill="both", expand=True)
            
            customtkinter.CTkLabel(
                oral_column,
                text="🎤 Oral",
                font=("Arial", 13, "bold"),
                text_color=("green", "lightgreen")
            ).pack(pady=(8, 5))
            
            # Entrées oral
            oral_inputs = customtkinter.CTkFrame(oral_column, fg_color="transparent")
            oral_inputs.pack(padx=10, pady=(0, 10))
            
            date_widgets['entry_date_oral'] = customtkinter.CTkEntry(
                oral_inputs,
                placeholder_text="📅 Date",
                font=("Arial", 11),
                height=35,
                width=140,
                corner_radius=6
            )
            date_widgets['entry_date_oral'].pack(pady=(0, 5))
            
            date_widgets['entry_heure_oral'] = customtkinter.CTkEntry(
                oral_inputs,
                placeholder_text="🕐 Heure",
                font=("Arial", 11),
                height=35,
                width=140,
                corner_radius=6
            )
            date_widgets['entry_heure_oral'].pack()
            
            # Calendrier oral
            cal_frame_oral = tk.Frame(oral_column, bg="lightgreen")
            cal_frame_oral.pack(pady=5)
            
            date_widgets['cal_oral'] = DateEntry(
                cal_frame_oral,
                width=10,
                background='green',
                foreground='white',
                borderwidth=1,
                date_pattern='yyyy-mm-dd',
                font=('Arial', 9)
            )
            date_widgets['cal_oral'].pack()
            
            # Heure oral
            time_compact_oral = customtkinter.CTkFrame(oral_column, fg_color="transparent")
            time_compact_oral.pack(pady=5)
            
            date_widgets['heure_oral_var'] = customtkinter.StringVar(value="14")
            date_widgets['minute_oral_var'] = customtkinter.StringVar(value="00")
            
            heure_row_oral = customtkinter.CTkFrame(time_compact_oral, fg_color="transparent")
            heure_row_oral.pack()
            
            customtkinter.CTkComboBox(
                heure_row_oral,
                values=[f"{h:02d}" for h in range(24)],
                variable=date_widgets['heure_oral_var'],
                width=50,
                height=25,
                font=("Arial", 10)
            ).pack(side="left")
            
            customtkinter.CTkLabel(heure_row_oral, text=":", font=("Arial", 10)).pack(side="left", padx=2)
            
            customtkinter.CTkComboBox(
                heure_row_oral,
                values=[f"{m:02d}" for m in range(0, 60, 15)],
                variable=date_widgets['minute_oral_var'],
                width=50,
                height=25,
                font=("Arial", 10)
            ).pack(side="left")
            
            # Boutons oral
            btn_frame_oral = customtkinter.CTkFrame(oral_column, fg_color="transparent")
            btn_frame_oral.pack(pady=8)
            
            customtkinter.CTkButton(
                btn_frame_oral,
                text="📅",
                width=30,
                height=25,
                font=("Arial", 10),
                fg_color=("green", "darkgreen"),
                command=lambda: appliquer_date_oral()
            ).pack(side="left", padx=(0, 5))
            
            customtkinter.CTkButton(
                btn_frame_oral,
                text="🕐",
                width=30,
                height=25,
                font=("Arial", 10),
                fg_color=("orange", "darkorange"),
                command=lambda: appliquer_heure_oral()
            ).pack(side="left")

        # Fonctions d'application des valeurs
        def appliquer_date_ecrit():
            try:
                date_selectionnee = date_widgets['cal_ecrit'].get_date()
                date_formatee = date_selectionnee.strftime('%Y-%m-%d')
                date_widgets['entry_date_ecrit'].delete(0, "end")
                date_widgets['entry_date_ecrit'].insert(0, date_formatee)
            except Exception as e:
                print(f"Erreur application date écrit: {e}")
        
        def appliquer_heure_ecrit():
            try:
                heure = date_widgets['heure_ecrit_var'].get()
                minute = date_widgets['minute_ecrit_var'].get()
                heure_formatee = f"{heure}:{minute}"
                date_widgets['entry_heure_ecrit'].delete(0, "end")
                date_widgets['entry_heure_ecrit'].insert(0, heure_formatee)
            except Exception as e:
                print(f"Erreur application heure écrit: {e}")
        
        def appliquer_date_oral():
            try:
                date_selectionnee = date_widgets['cal_oral'].get_date()
                date_formatee = date_selectionnee.strftime('%Y-%m-%d')
                date_widgets['entry_date_oral'].delete(0, "end")
                date_widgets['entry_date_oral'].insert(0, date_formatee)
            except Exception as e:
                print(f"Erreur application date oral: {e}")
        
        def appliquer_heure_oral():
            try:
                heure = date_widgets['heure_oral_var'].get()
                minute = date_widgets['minute_oral_var'].get()
                heure_formatee = f"{heure}:{minute}"
                date_widgets['entry_heure_oral'].delete(0, "end")
                date_widgets['entry_heure_oral'].insert(0, heure_formatee)
            except Exception as e:
                print(f"Erreur application heure oral: {e}")


    # === FONCTIONS DE VALIDATION ET BD ===

    def valider_champs():
        """Valide les champs obligatoires avec les heures"""
        try:
            titre = entry_titre.get().strip()
            type_concours = type_combobox.get()
            categorie = categorie_combobox.get()
            sous_categorie = sous_combobox.get()
            etablissement = etablissement_combobox.get()
            specialite = specialite_combobox.get()
            
            if not all([titre, type_concours, categorie, sous_categorie, etablissement]):
                messagebox.showwarning("⚠ Champs requis", 
                                     "Veuillez remplir tous les champs obligatoires.")
                return False
            
            if specialite == "🎯 Sélectionner une spécialité..." or specialite == "➕ Ajouter nouvelle..." or not specialite:
                messagebox.showwarning("⚠ Spécialité requise", 
                                     "Veuillez sélectionner une spécialité valide.")
                return False
            
            dates_info = {}
            
            if type_concours == "Écrit":
                if 'entry_date_ecrit' not in date_widgets:
                    messagebox.showerror("❌ Erreur", "Champ date écrit non trouvé.")
                    return False
                
                date_ecrit = date_widgets['entry_date_ecrit'].get().strip()
                heure_ecrit = date_widgets.get('entry_heure_ecrit', None)
                
                if not date_ecrit:
                    messagebox.showwarning("⚠ Date requise", "Veuillez saisir la date de l'écrit.")
                    return False
                
                try:
                    datetime.strptime(date_ecrit, '%Y-%m-%d')
                    dates_info['date_ecrit'] = date_ecrit
                    dates_info['date_oral'] = None
                    
                    # Valider l'heure si fournie
                    if heure_ecrit:
                        heure_str = heure_ecrit.get().strip()
                        if heure_str:
                            # Accepter HH:MM ou H:MM
                            if re.match(r'^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$', heure_str):
                                dates_info['heure_ecrit'] = heure_str
                            else:
                                messagebox.showerror("❌ Format invalide", "Format d'heure : HH:MM (ex: 08:30)")
                                return False
                        else:
                            dates_info['heure_ecrit'] = None
                    else:
                        dates_info['heure_ecrit'] = None
                    
                    dates_info['heure_oral'] = None
                    
                except ValueError:
                    messagebox.showerror("❌ Format invalide", "Format de date : YYYY-MM-DD")
                    return False
                    
            elif type_concours == "Oral":
                if 'entry_date_oral' not in date_widgets:
                    messagebox.showerror("❌ Erreur", "Champ date oral non trouvé.")
                    return False
                    
                date_oral = date_widgets['entry_date_oral'].get().strip()
                heure_oral = date_widgets.get('entry_heure_oral', None)
                
                if not date_oral:
                    messagebox.showwarning("⚠ Date requise", "Veuillez saisir la date de l'oral.")
                    return False
                
                try:
                    datetime.strptime(date_oral, '%Y-%m-%d')
                    dates_info['date_ecrit'] = None
                    dates_info['date_oral'] = date_oral
                    dates_info['heure_ecrit'] = None
                    
                    # Valider l'heure si fournie
                    if heure_oral:
                        heure_str = heure_oral.get().strip()
                        if heure_str:
                            if re.match(r'^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$', heure_str):
                                dates_info['heure_oral'] = heure_str
                            else:
                                messagebox.showerror("❌ Format invalide", "Format d'heure : HH:MM (ex: 14:00)")
                                return False
                        else:
                            dates_info['heure_oral'] = None
                    else:
                        dates_info['heure_oral'] = None
                        
                except ValueError:
                    messagebox.showerror("❌ Format invalide", "Format de date : YYYY-MM-DD")
                    return False
                    
            elif type_concours == "Écrit + Oral":
                if 'entry_date_ecrit' not in date_widgets or 'entry_date_oral' not in date_widgets:
                    messagebox.showerror("❌ Erreur", "Champs de dates non trouvés.")
                    return False
                    
                date_ecrit = date_widgets['entry_date_ecrit'].get().strip()
                date_oral = date_widgets['entry_date_oral'].get().strip()
                heure_ecrit = date_widgets.get('entry_heure_ecrit', None)
                heure_oral = date_widgets.get('entry_heure_oral', None)
                
                if not date_ecrit or not date_oral:
                    messagebox.showwarning("⚠ Dates requises", 
                                         "Veuillez saisir les dates de l'écrit ET de l'oral.")
                    return False
                
                try:
                    date_ecrit_obj = datetime.strptime(date_ecrit, '%Y-%m-%d')
                    date_oral_obj = datetime.strptime(date_oral, '%Y-%m-%d')
                    
                    if date_oral_obj <= date_ecrit_obj:
                        messagebox.showwarning("⚠ Dates incohérentes", 
                                             "La date de l'oral doit être postérieure à celle de l'écrit.")
                        return False
                    
                    dates_info['date_ecrit'] = date_ecrit
                    dates_info['date_oral'] = date_oral
                    
                    # Valider les heures si fournies
                    if heure_ecrit:
                        heure_ecrit_str = heure_ecrit.get().strip()
                        if heure_ecrit_str:
                            if re.match(r'^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$', heure_ecrit_str):
                                dates_info['heure_ecrit'] = heure_ecrit_str
                            else:
                                messagebox.showerror("❌ Format invalide", "Format d'heure écrit : HH:MM")
                                return False
                        else:
                            dates_info['heure_ecrit'] = None
                    else:
                        dates_info['heure_ecrit'] = None
                    
                    if heure_oral:
                        heure_oral_str = heure_oral.get().strip()
                        if heure_oral_str:
                            if re.match(r'^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$', heure_oral_str):
                                dates_info['heure_oral'] = heure_oral_str
                            else:
                                messagebox.showerror("❌ Format invalide", "Format d'heure oral : HH:MM")
                                return False
                        else:
                            dates_info['heure_oral'] = None
                    else:
                        dates_info['heure_oral'] = None
                        
                except ValueError:
                    messagebox.showerror("❌ Format invalide", "Format des dates : YYYY-MM-DD")
                    return False
            
            valider_champs.dates_info = dates_info
            return True
            
        except Exception as e:
            messagebox.showerror("❌ Erreur Validation", f"Erreur lors de la validation: {str(e)}")
            return False

    def construire_requete_insertion(bd_structure):
        """Construit la requête d'insertion avec support des heures"""
        base_fields = [
            "titre", "date_ecrit", "date_oral", "description", "type_concours",
            "nb_candidats", "local", "id_sous_categorie", "id_etablissement"
        ]
        
        base_placeholders = ["%s"] * len(base_fields)
        
        # Ajouter les heures si supportées
        if bd_structure.get("has_heure_ecrit"):
            base_fields.append("heure_ecrit")
            base_placeholders.append("%s")
        
        if bd_structure.get("has_heure_oral"):
            base_fields.append("heure_oral")
            base_placeholders.append("%s")
        
        if bd_structure.get("has_specialite"):
            base_fields.append("specialite")
            base_placeholders.append("%s")
        elif bd_structure.get("has_id_specialite"):
            base_fields.append("id_specialite")
            base_placeholders.append("%s")
        
        if bd_structure.get("has_created_by"):
            base_fields.append("created_by")
            base_placeholders.append("%s")
        
        if bd_structure.get("has_created_time"):
            base_fields.append("created_time")
            base_placeholders.append("%s")
        
        fields_str = ", ".join(base_fields)
        placeholders_str = ", ".join(base_placeholders)
        
        return f"INSERT INTO concours ({fields_str}) VALUES ({placeholders_str})", base_fields

    def construire_requete_update(bd_structure):
        """🔧 Construit la requête de mise à jour avec support des heures"""
        base_fields = [
            "titre=%s", "date_ecrit=%s", "date_oral=%s", "description=%s", 
            "type_concours=%s", "nb_candidats=%s", "local=%s", "id_sous_categorie=%s", 
            "id_etablissement=%s"
        ]
        
        field_names = [
            "titre", "date_ecrit", "date_oral", "description", "type_concours",
            "nb_candidats", "local", "id_sous_categorie", "id_etablissement"
        ]
        
        # Ajouter les heures si supportées
        if bd_structure.get("has_heure_ecrit"):
            base_fields.append("heure_ecrit=%s")
            field_names.append("heure_ecrit")
        
        if bd_structure.get("has_heure_oral"):
            base_fields.append("heure_oral=%s")
            field_names.append("heure_oral")
        
        if bd_structure.get("has_specialite"):
            base_fields.append("specialite=%s")
            field_names.append("specialite")
        elif bd_structure.get("has_id_specialite"):
            base_fields.append("id_specialite=%s")
            field_names.append("id_specialite")
        
        if bd_structure.get("has_updated_by"):
            base_fields.append("updated_by=%s")
            field_names.append("updated_by")
        
        if bd_structure.get("has_updated_at"):
            base_fields.append("updated_at=%s")
            field_names.append("updated_at")
        
        fields_str = ", ".join(base_fields)
        
        return f"UPDATE concours SET {fields_str} WHERE id_concours=%s", field_names

    def construire_requete_select(bd_structure):
        """🔧 Construit la requête SELECT avec support des heures"""
        base_fields = [
            "c.id_concours", "c.titre", "c.date_ecrit", "c.date_oral", "c.description", 
            "c.type_concours", "COALESCE(cat.nom_categorie, 'Non définie') as nom_categorie", 
            "c.nb_candidats", "c.local", "COALESCE(sc.nom_sous_categorie, 'Non définie') as nom_sous_categorie"
        ]
        
        if bd_structure.get("has_specialite"):
            base_fields.append("c.specialite")
        elif bd_structure.get("has_id_specialite"):
            base_fields.append("COALESCE(s.nom_specialite, 'Non spécifiée') as specialite")
        else:
            base_fields.append("'Non spécifiée' as specialite")
        
        if bd_structure.get("has_created_by"):
            base_fields.append("c.created_by")
        else:
            base_fields.append("'Système' as created_by")
        
        if bd_structure.get("has_created_time"):
            base_fields.append("c.created_time")
        else:
            base_fields.append("NOW() as created_time")
        
        base_fields.append("COALESCE(e.nom_etablissement, 'Non spécifié') as nom_etablissement")
        
        if bd_structure.get("has_updated_by"):
            base_fields.append("c.updated_by")
        else:
            base_fields.append("NULL as updated_by")
        
        if bd_structure.get("has_updated_at"):
            base_fields.append("c.updated_at")
        else:
            base_fields.append("NULL as updated_at")
        
        # Ajouter les heures
        if bd_structure.get("has_heure_ecrit"):
            base_fields.append("c.heure_ecrit")
        else:
            base_fields.append("NULL as heure_ecrit")
        
        if bd_structure.get("has_heure_oral"):
            base_fields.append("c.heure_oral")
        else:
            base_fields.append("NULL as heure_oral")
        
        fields_str = ", ".join(base_fields)
        
        joins = """
            FROM concours c
            LEFT JOIN sous_categorie sc ON c.id_sous_categorie = sc.id_sous_categorie
            LEFT JOIN categorie cat ON sc.id_categorie = cat.id_categorie
            LEFT JOIN etablissements e ON c.id_etablissement = e.id_etablissement
        """
        
        if bd_structure.get("has_id_specialite"):
            joins += " LEFT JOIN specialite s ON c.id_specialite = s.id_specialite"
        
        return f"SELECT {fields_str} {joins}"

    def ajouter_concours():
        """✅ Ajoute ou modifie un concours avec support des heures"""
        if not valider_champs():
            return

        try:
            bd_structure = verifier_structure_bd()
            if "error" in bd_structure:
                messagebox.showerror("❌ Erreur BD", f"Erreur structure BD : {bd_structure['error']}")
                return

            dates_info = getattr(valider_champs, 'dates_info', {})
            
            titre = entry_titre.get().strip()
            description = desc_textbox.get("1.0", "end-1c").strip() or "Aucune description"
            type_concours = type_combobox.get()
            categorie = categorie_combobox.get()
            sous_categorie = sous_combobox.get()
            nb_candidats = entry_nb.get().strip() or "0"
            local = entry_local.get().strip() or "Non spécifié"
            etablissement_nom = etablissement_combobox.get()
            specialite = specialite_combobox.get()
            
            # 🔑 Récupération automatique du nom d'admin
            admin_actuel = demander_nom_admin_si_necessaire()
            heure_actuelle = datetime.now()

            nb_candidats = int(nb_candidats) if nb_candidats.isdigit() else 0
            
            etablissement_id = get_etablissement_id(etablissement_nom)
            if not etablissement_id:
                messagebox.showerror("❌ Erreur", "Établissement non trouvé.")
                return
            
            conn = connect_db()
            if conn is None:
                messagebox.showerror("❌ Erreur", "Impossible de se connecter à la base de données")
                return
                
            cursor = conn.cursor()
            
            # Gestion des catégories et sous-catégories
            try:
                cursor.execute("SELECT id_categorie FROM categorie WHERE nom_categorie = %s", (categorie,))
                id_cat = cursor.fetchone()
                
                if not id_cat:
                    cursor.execute("INSERT INTO categorie (nom_categorie) VALUES (%s)", (categorie,))
                    id_cat = (cursor.lastrowid,)
                    conn.commit()
                
                cursor.execute("""
                    SELECT id_sous_categorie FROM sous_categorie
                    WHERE nom_sous_categorie = %s AND id_categorie = %s
                """, (sous_categorie, id_cat[0]))
                id_sous = cursor.fetchone()
                
                if not id_sous:
                    cursor.execute("""
                        INSERT INTO sous_categorie (nom_sous_categorie, id_categorie) 
                        VALUES (%s, %s)
                    """, (sous_categorie, id_cat[0]))
                    id_sous = (cursor.lastrowid,)
                    conn.commit()
                
            except Exception as e:
                messagebox.showerror("❌ Erreur", f"Erreur avec les catégories : {str(e)}")
                conn.close()
                return

            # Préparer les valeurs de base
            base_values = [
                titre, dates_info.get('date_ecrit'), dates_info.get('date_oral'), 
                description, type_concours, nb_candidats, local, id_sous[0], 
                etablissement_id
            ]

            # Mode modification
            if bouton_ajouter.cget("text") == "💾 Modifier":
                update_query, field_names = construire_requete_update(bd_structure)
                
                update_values = base_values.copy()
                
                # Ajouter les heures
                if bd_structure.get("has_heure_ecrit"):
                    update_values.append(dates_info.get('heure_ecrit'))
                if bd_structure.get("has_heure_oral"):
                    update_values.append(dates_info.get('heure_oral'))
                
                if bd_structure.get("has_specialite"):
                    update_values.append(specialite)
                elif bd_structure.get("has_id_specialite"):
                    update_values.append(1)  # Valeur par défaut
                
                if bd_structure.get("has_updated_by"):
                    update_values.append(admin_actuel)
                if bd_structure.get("has_updated_at"):
                    update_values.append(heure_actuelle)
                
                update_values.append(id_modif[0])
                
                cursor.execute(update_query, update_values)
                message_succes = f"✅ Concours modifié avec succès!\n👤 Par: {admin_actuel}\n🕐 À: {heure_actuelle.strftime('%Y-%m-%d %H:%M:%S')}"
                bouton_ajouter.configure(text="➕ Ajouter")
            
            # Mode ajout
            else:
                insert_query, field_names = construire_requete_insertion(bd_structure)
                
                insert_values = base_values.copy()
                
                # Ajouter les heures
                if bd_structure.get("has_heure_ecrit"):
                    insert_values.append(dates_info.get('heure_ecrit'))
                if bd_structure.get("has_heure_oral"):
                    insert_values.append(dates_info.get('heure_oral'))
                
                if bd_structure.get("has_specialite"):
                    insert_values.append(specialite)
                elif bd_structure.get("has_id_specialite"):
                    insert_values.append(1)  # Valeur par défaut
                
                if bd_structure.get("has_created_by"):
                    insert_values.append(admin_actuel)
                if bd_structure.get("has_created_time"):
                    insert_values.append(heure_actuelle)
                
                cursor.execute(insert_query, insert_values)
                message_succes = f"✅ Concours ajouté avec succès!\n👤 Créé par: {admin_actuel}\n🕐 À: {heure_actuelle.strftime('%Y-%m-%d %H:%M:%S')}"

            conn.commit()
            conn.close()
            
            messagebox.showinfo("Succès", message_succes)
            reset_formulaire()
            charger_concours()
            
        except ValueError:
            messagebox.showerror("❌ Erreur", "Le nombre de candidats doit être un nombre valide.")
        except Exception as e:
            messagebox.showerror("❌ Erreur", f"Erreur lors de l'opération : {str(e)}")

    def charger_concours():
        """📊 Charge et affiche la liste des concours avec heures"""
        global concours_data
        
        try:
            bd_structure = verifier_structure_bd()
            if "error" in bd_structure:
                messagebox.showerror("❌ Erreur BD", f"Erreur structure BD : {bd_structure['error']}")
                return
            
            conn = connect_db()
            if conn is None:
                messagebox.showerror("❌ Erreur", "Impossible de se connecter à la base de données")
                return
                
            cursor = conn.cursor()
            
            select_query = construire_requete_select(bd_structure)
            select_query += " ORDER BY c.id_concours DESC"
            
            cursor.execute(select_query)
            rows = cursor.fetchall()
            conn.close()

            afficher_concours_liste(rows)
        except Exception as e:
            messagebox.showerror("❌ Erreur", f"Erreur lors du chargement des concours : {str(e)}")
            print(f"Debug - Erreur chargement: {e}")

    def afficher_concours_liste(concours_list):
        """📊 Affiche la liste des concours"""
        try:
            # Nettoyer l'affichage existant
            for widget in concours_list_frame.winfo_children():
                widget.destroy()

            if not concours_list:
                no_data_frame = customtkinter.CTkFrame(
                    concours_list_frame,
                    fg_color=("gray90", "gray20"),
                    corner_radius=15
                )
                no_data_frame.pack(padx=20, pady=50, fill="x")
                
                customtkinter.CTkLabel(
                    no_data_frame,
                    text="📋 Aucun concours trouvé\n\n➕ Ajoutez votre premier concours",
                    font=("Arial", 16, "bold"),
                    text_color=("gray60", "gray70")
                ).pack(pady=40)
                return

            # Header statistiques
            stats_frame = customtkinter.CTkFrame(
                concours_list_frame,
                fg_color=("lightblue", "darkblue"),
                corner_radius=15
            )
            stats_frame.pack(padx=20, pady=(0, 20), fill="x")
            
            customtkinter.CTkLabel(
                stats_frame,
                text=f"📊 Total: {len(concours_list)} concours",
                font=("Arial", 14, "bold"),
                text_color="white"
            ).pack(pady=15)

            # Créer les cartes de concours
            for index, row in enumerate(concours_list, start=1):
                create_concours_card(row, index)
                
        except Exception as e:
            messagebox.showerror("❌ Erreur Affichage", f"Erreur lors de l'affichage: {str(e)}")
        
        except Exception as e:
            messagebox.showerror("❌ Erreur", f"Erreur lors du chargement des concours : {str(e)}")
            print(f"Debug - Erreur chargement: {e}")

    def create_concours_card(row, index):
        """Crée une carte pour afficher un concours avec heures - CORRIGÉ"""
        try:
            id_concours = row[0]
            
            carte = customtkinter.CTkFrame(
                concours_list_frame,
                fg_color=("white", "gray25"),
                corner_radius=15,
                border_width=2,
                border_color=("gray85", "gray35")
            )
            carte.pack(padx=20, pady=10, fill="x")

            # En-tête
            header_frame = customtkinter.CTkFrame(
                carte,
                fg_color=("blue", "darkblue"),
                corner_radius=10
            )
            header_frame.pack(fill="x", padx=15, pady=15)
            
            type_icons = {"Écrit": "📝", "Oral": "🎤", "Écrit + Oral": "📝🎤"}
            icon = type_icons.get(str(row[5]) if len(row) > 5 else "", "🎓")
            
            titre_display = str(row[1]) if len(row) > 1 and row[1] else "Titre non spécifié"
            
            customtkinter.CTkLabel(
                header_frame,
                text=f"{icon} Concours #{index:03d} - {titre_display}",
                font=("Arial", 16, "bold"),
                text_color="white"
            ).pack(pady=12)

            # Corps de la carte
            content_frame = customtkinter.CTkFrame(carte, fg_color="transparent")
            content_frame.pack(fill="x", padx=15, pady=(0, 15))

            # Informations principales
            info_frame = customtkinter.CTkFrame(content_frame, fg_color="transparent")
            info_frame.pack(fill="x", pady=10)

            # Fonction sécurisée pour récupérer les données
            def safe_get(row, index, default="Non spécifié"):
                try:
                    if len(row) > index and row[index] is not None and str(row[index]).strip():
                        return str(row[index])
                    return default
                except:
                    return default

            # Données en colonnes avec gestion sécurisée des index
            columns_data = [
                [
                    ("📝 Type", safe_get(row, 5, "Non spécifié")),
                    ("👥 Candidats", safe_get(row, 7, "0"))
                ],
                [
                    ("🎯 Spécialité", safe_get(row, 10, "Non spécifiée")),
                    ("📍 Local", safe_get(row, 8, "Non spécifié"))
                ],
                [
                    ("🏷 Catégorie", safe_get(row, 6, "Non spécifiée")),
                    ("📋 Sous-cat.", safe_get(row, 9, "Non spécifiée"))
                ],
                [
                    ("🏫 Établissement", safe_get(row, 13, "Non spécifié")),
                    ("👤 Créé par", safe_get(row, 11, "Système"))
                ]
            ]

            # Créer 4 colonnes
            for i, col_data in enumerate(columns_data):
                col = customtkinter.CTkFrame(info_frame, fg_color="transparent")
                col.pack(side="left", fill="both", expand=True, padx=(0 if i == 0 else 5, 0 if i == 3 else 5))
                
                for label, value in col_data:
                    display_value = value if len(str(value)) <= 20 else str(value)[:17] + "..."
                    
                    customtkinter.CTkLabel(
                        col,
                        text=f"{label}:",
                        font=("Arial", 11, "bold"),
                        anchor="w",
                        text_color=("gray30", "gray70")
                    ).pack(anchor="w", pady=(2, 0))
                    
                    customtkinter.CTkLabel(
                        col,
                        text=display_value,
                        font=("Arial", 11),
                        anchor="w",
                        text_color=("gray20", "gray80")
                    ).pack(anchor="w", pady=(0, 8))

            # Affichage des dates ET HEURES
            dates_frame = customtkinter.CTkFrame(content_frame, fg_color="transparent")
            dates_frame.pack(fill="x", pady=(5, 10))
            
            date_ecrit = safe_get(row, 2, None)
            date_oral = safe_get(row, 3, None)
            heure_ecrit = safe_get(row, 16, None) if len(row) > 16 else None
            heure_oral = safe_get(row, 17, None) if len(row) > 17 else None
            
            if date_ecrit and date_ecrit != 'None' and date_ecrit != 'Non spécifié':
                date_heure_ecrit = f"📅 Date Écrit: {date_ecrit}"
                if heure_ecrit and heure_ecrit != 'None':
                    date_heure_ecrit += f" à {heure_ecrit}"
                    
                customtkinter.CTkLabel(
                    dates_frame,
                    text=date_heure_ecrit,
                    font=("Arial", 12, "bold"),
                    text_color=("blue", "lightblue")
                ).pack(side="left", padx=(0, 20))
            
            if date_oral and date_oral != 'None' and date_oral != 'Non spécifié':
                date_heure_oral = f"🎤 Date Oral: {date_oral}"
                if heure_oral and heure_oral != 'None':
                    date_heure_oral += f" à {heure_oral}"
                    
                customtkinter.CTkLabel(
                    dates_frame,
                    text=date_heure_oral,
                    font=("Arial", 12, "bold"),
                    text_color=("green", "lightgreen")
                ).pack(side="left")

            # Boutons d'action
            btn_frame = customtkinter.CTkFrame(carte, fg_color="transparent")
            btn_frame.pack(padx=15, pady=(10, 15), anchor="e")

            customtkinter.CTkButton(
                btn_frame,
                text="✏ Modifier",
                font=("Arial", 12, "bold"),
                fg_color=("orange", "darkorange"),
                hover_color=("darkorange", "orange"),
                width=130,
                height=35,
                command=lambda r=row: charger_pour_modification(r)
            ).pack(side="left", padx=(0, 12))

            customtkinter.CTkButton(
                btn_frame,
                text="🗑 Supprimer",
                font=("Arial", 12, "bold"),
                fg_color=("red", "darkred"),
                hover_color=("darkred", "red"),
                width=130,
                height=35,
                command=lambda i=id_concours, t=titre_display: supprimer_concours(i, t)
            ).pack(side="left")
            
        except Exception as e:
            print(f"Erreur création carte concours: {e}")

    def charger_pour_modification(row):
        """Charge les données pour modification avec gestion des heures - CORRIGÉ"""
        try:
            id_modif.clear()
            id_modif.append(row[0])
            
            # Nettoyer et remplir le titre
            entry_titre.delete(0, "end")
            if len(row) > 1 and row[1]:
                entry_titre.insert(0, str(row[1]))
            
            # Nettoyer et remplir la description
            desc_textbox.delete("1.0", "end")
            if len(row) > 4 and row[4]:
                desc_textbox.insert("1.0", str(row[4]))
            
            # Configurer le type de concours
            type_concours = str(row[5]) if len(row) > 5 and row[5] else "Écrit"
            type_combobox.set(type_concours)
            gerer_affichage_dates()
            
            # Remplir les dates et heures selon le type
            if type_concours == "Écrit":
                if 'entry_date_ecrit' in date_widgets and len(row) > 2 and row[2]:
                    date_widgets['entry_date_ecrit'].delete(0, "end")
                    date_widgets['entry_date_ecrit'].insert(0, str(row[2]))
                if 'entry_heure_ecrit' in date_widgets and len(row) > 16 and row[16]:
                    date_widgets['entry_heure_ecrit'].delete(0, "end")
                    date_widgets['entry_heure_ecrit'].insert(0, str(row[16]))
                    
            elif type_concours == "Oral":
                if 'entry_date_oral' in date_widgets and len(row) > 3 and row[3]:
                    date_widgets['entry_date_oral'].delete(0, "end")
                    date_widgets['entry_date_oral'].insert(0, str(row[3]))
                if 'entry_heure_oral' in date_widgets and len(row) > 17 and row[17]:
                    date_widgets['entry_heure_oral'].delete(0, "end")
                    date_widgets['entry_heure_oral'].insert(0, str(row[17]))
                    
            elif type_concours == "Écrit + Oral":
                if 'entry_date_ecrit' in date_widgets and len(row) > 2 and row[2]:
                    date_widgets['entry_date_ecrit'].delete(0, "end")
                    date_widgets['entry_date_ecrit'].insert(0, str(row[2]))
                if 'entry_heure_ecrit' in date_widgets and len(row) > 16 and row[16]:
                    date_widgets['entry_heure_ecrit'].delete(0, "end")
                    date_widgets['entry_heure_ecrit'].insert(0, str(row[16]))
                if 'entry_date_oral' in date_widgets and len(row) > 3 and row[3]:
                    date_widgets['entry_date_oral'].delete(0, "end")
                    date_widgets['entry_date_oral'].insert(0, str(row[3]))
                if 'entry_heure_oral' in date_widgets and len(row) > 17 and row[17]:
                    date_widgets['entry_heure_oral'].delete(0, "end")
                    date_widgets['entry_heure_oral'].insert(0, str(row[17]))
            
            # Configurer les catégories
            if len(row) > 6 and row[6]:
                categorie_combobox.set(str(row[6]))
                mettre_a_jour_sous_categorie()
            if len(row) > 9 and row[9]:
                sous_combobox.set(str(row[9]))
            
            # Remplir les autres champs
            entry_nb.delete(0, "end")
            if len(row) > 7 and row[7]:
                entry_nb.insert(0, str(row[7]))
            
            entry_local.delete(0, "end")
            if len(row) > 8 and row[8]:
                entry_local.insert(0, str(row[8]))
            
            if len(row) > 13 and row[13]:
                etablissement_combobox.set(str(row[13]))
            if len(row) > 10 and row[10]:
                specialite_combobox.set(str(row[10]))
            
            bouton_ajouter.configure(text="💾 Modifier")
            
        except Exception as e:
            messagebox.showerror("❌ Erreur", f"Erreur lors du chargement pour modification : {str(e)}")

    def supprimer_concours(id_concours, titre_concours):
        """Supprime un concours avec nom d'admin automatique"""
        confirm = messagebox.askyesno(
            "⚠ Confirmation", 
            f"Supprimer le concours :\n{titre_concours}\n\n⚠ Action irréversible!"
        )
        
        if confirm:
            code = simpledialog.askstring(
                "🔐 Sécurité", 
                "Code de vérification :\n(Code : 5555)",
                show='*'
            )
            
            if code == "5555":
                try:
                    admin_actuel = demander_nom_admin_si_necessaire()
                    heure_suppression = datetime.now()
                    
                    conn = connect_db()
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM concours WHERE id_concours = %s", (id_concours,))
                    conn.commit()
                    conn.close()
                    
                    messagebox.showinfo("✅ Succès", 
                                      f"Concours supprimé avec succès!\n👤 Par: {admin_actuel}\n🕐 À: {heure_suppression.strftime('%Y-%m-%d %H:%M:%S')}")
                    charger_concours()
                except Exception as e:
                    messagebox.showerror("❌ Erreur", f"Erreur suppression : {str(e)}")
            else:
                messagebox.showwarning("❌ Refusé", "Code incorrect.")

    def reset_formulaire():
        """Reset du formulaire avec heures - CORRIGÉ"""
        try:
            entry_titre.delete(0, "end")
            desc_textbox.delete("1.0", "end")
            entry_nb.delete(0, "end")
            entry_local.delete(0, "end")
            
            type_combobox.set("Écrit")
            gerer_affichage_dates()
            
            # Réinitialiser aussi les heures
            if 'entry_heure_ecrit' in date_widgets:
                date_widgets['entry_heure_ecrit'].delete(0, "end")
            if 'entry_heure_oral' in date_widgets:
                date_widgets['entry_heure_oral'].delete(0, "end")
            
            categorie_combobox.set("Technicien")
            mettre_a_jour_sous_categorie()
            
            etablissements_names = charger_etablissements()
            specialites_names = charger_specialites()
            
            if etablissements_names:
                etablissement_combobox.configure(values=etablissements_names)
                etablissement_combobox.set(etablissements_names[0])
            
            if specialites_names:
                specialite_combobox.configure(values=["🎯 Sélectionner une spécialité..."] + specialites_names + ["➕ Ajouter nouvelle..."])
                specialite_combobox.set("🎯 Sélectionner une spécialité...")
            
            bouton_ajouter.configure(text="➕ Ajouter")
            id_modif.clear()
            
        except Exception as e:
            print(f"Erreur reset formulaire: {e}")

    # === INTERFACE UTILISATEUR ===

    # Chargement initial des données
    etablissements_names = charger_etablissements()
    specialites_names = charger_specialites()

    # Header
    header_frame = customtkinter.CTkFrame(
        contenu_frame,
        fg_color=("blue", "darkblue"),
        corner_radius=15
    )
    header_frame.pack(fill="x", pady=(0, 20), padx=20)

    admin_actuel = demander_nom_admin_si_necessaire()

    customtkinter.CTkLabel(
        header_frame,
        text=f"🎓 Gestion des Concours\n👤 Connecté: {admin_actuel}",
        font=("Arial", 18, "bold"),
        text_color="white"
    ).pack(pady=20)


    # === FORMULAIRE ===

    form_frame = customtkinter.CTkFrame(
        contenu_frame,
        fg_color=("white", "gray25"),
        corner_radius=15,
        border_width=2,
        border_color=("gray85", "gray35")
    )
    form_frame.pack(fill="x", pady=(0, 20), padx=20)

    customtkinter.CTkLabel(
        form_frame,
        text="➕ Formulaire de Concours",
        font=("Arial", 18, "bold"),
        text_color=("gray20", "white")
    ).pack(pady=(20, 15))

    # Zone des champs
    fields_frame = customtkinter.CTkFrame(form_frame, fg_color="transparent")
    fields_frame.pack(padx=30, pady=(0, 25))

    # Titre
    row1 = customtkinter.CTkFrame(fields_frame, fg_color="transparent")
    row1.pack(fill="x", pady=8)

    entry_titre = customtkinter.CTkEntry(
        row1,
        placeholder_text="📝 Titre du concours (obligatoire)",
        font=("Arial", 14),
        height=45,
        corner_radius=12,
        border_width=2
    )
    entry_titre.pack(fill="x")

    # Type et Spécialité
    type_row = customtkinter.CTkFrame(fields_frame, fg_color="transparent")
    type_row.pack(fill="x", pady=8)

    type_combobox = customtkinter.CTkComboBox(
        type_row,
        values=["Écrit", "Oral", "Écrit + Oral"],
        font=("Arial", 13),
        height=45,
        width=220,
        corner_radius=12,
        command=gerer_affichage_dates
    )
    type_combobox.set("Écrit")
    type_combobox.pack(side="left", padx=(0, 15))

    specialite_combobox = customtkinter.CTkComboBox(
        type_row,
        values=["🎯 Sélectionner une spécialité..."] + specialites_names + ["➕ Ajouter nouvelle..."],
        font=("Arial", 13),
        height=45,
        corner_radius=12,
        command=gerer_selection_specialite
    )
    specialite_combobox.set("🎯 Sélectionner une spécialité...")
    specialite_combobox.pack(side="left", fill="x", expand=True)

    # Description
    desc_section = customtkinter.CTkFrame(fields_frame, fg_color="transparent")
    desc_section.pack(fill="x", pady=8)

    customtkinter.CTkLabel(
        desc_section,
        text="📋 Description du concours :",
        font=("Arial", 14, "bold"),
        text_color=("gray20", "gray80")
    ).pack(anchor="w", pady=(0, 8))

    desc_textbox = customtkinter.CTkTextbox(
        desc_section,
        height=75,
        font=("Arial", 12),
        corner_radius=12,
        fg_color=("white", "gray20"),
        border_width=2,
        border_color=("gray70", "gray30")
    )
    desc_textbox.pack(fill="x")
    desc_textbox.bind("<KeyRelease>", ajuster_taille_description)

    # Catégories et Candidats
    row3 = customtkinter.CTkFrame(fields_frame, fg_color="transparent")
    row3.pack(fill="x", pady=8)

    categorie_combobox = customtkinter.CTkComboBox(
        row3,
        values=list(sous_categories.keys()),
        font=("Arial", 13),
        height=45,
        width=250,
        corner_radius=12,
        command=mettre_a_jour_sous_categorie
    )
    categorie_combobox.set("Technicien")
    categorie_combobox.pack(side="left", padx=(0, 15))

    sous_combobox = customtkinter.CTkComboBox(
        row3,
        values=sous_categories["Technicien"],
        font=("Arial", 13),
        height=45,
        width=350,
        corner_radius=12
    )
    sous_combobox.set(sous_categories["Technicien"][0])
    sous_combobox.pack(side="left", padx=(0, 15))

    entry_nb = customtkinter.CTkEntry(
        row3,
        placeholder_text="👥 Nombre candidats",
        font=("Arial", 13),
        height=45,
        width=160,
        corner_radius=12
    )
    entry_nb.pack(side="right")

    # Établissement et Local
    row4 = customtkinter.CTkFrame(fields_frame, fg_color="transparent")
    row4.pack(fill="x", pady=8)

    etablissement_combobox = customtkinter.CTkComboBox(
        row4,
        values=etablissements_names,
        font=("Arial", 13),
        height=45,
        width=320,
        corner_radius=12
    )
    if etablissements_names:
        etablissement_combobox.set(etablissements_names[0])
    etablissement_combobox.pack(side="left", padx=(0, 15))

    entry_local = customtkinter.CTkEntry(
        row4,
        placeholder_text="📍 Local du concours (optionnel)",
        font=("Arial", 13),
        height=45,
        corner_radius=12
    )
    entry_local.pack(side="left", fill="x", expand=True)

    # Initialiser dates avec calendriers Windows et heures
    gerer_affichage_dates()

    # Boutons
    action_frame = customtkinter.CTkFrame(fields_frame, fg_color="transparent")
    action_frame.pack(fill="x", pady=25)

    bouton_ajouter = customtkinter.CTkButton(
        action_frame,
        text="➕ Ajouter Concours",
        font=("Arial", 14, "bold"),
        height=50,
        width=180,
        corner_radius=15,
        fg_color=("green", "darkgreen"),
        hover_color=("darkgreen", "green"),
        command=ajouter_concours
    )
    bouton_ajouter.pack(side="left", padx=(0, 15))

    bouton_reset = customtkinter.CTkButton(
        action_frame,
        text="🔄 Réinitialiser",
        font=("Arial", 14, "bold"),
        height=50,
        width=160,
        corner_radius=15,
        fg_color=("gray", "gray40"),
        hover_color=("gray40", "gray"),
        command=reset_formulaire
    )
    bouton_reset.pack(side="left", padx=(0, 15))

    customtkinter.CTkButton(
        action_frame,
        text="🔄 Actualiser Liste",
        font=("Arial", 14, "bold"),
        height=50,
        width=160,
        corner_radius=15,
        fg_color=("blue", "darkblue"),
        hover_color=("darkblue", "blue"),
        command=charger_concours
    ).pack(side="left")

    # === SECTION LISTE DES CONCOURS ===

    list_header = customtkinter.CTkFrame(
        contenu_frame,
        fg_color=("gray90", "gray20"),
        corner_radius=15
    )
    list_header.pack(fill="x", pady=(0, 15), padx=20)

    customtkinter.CTkLabel(
        list_header,
        text="📋 Liste des Concours",
        font=("Arial", 18, "bold"),
        text_color=("gray20", "white")
    ).pack(pady=18)

    # Frame scrollable pour la liste
    concours_list_frame = customtkinter.CTkScrollableFrame(
        contenu_frame,
        fg_color="transparent",
        height=500,
        corner_radius=15
    )
    concours_list_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
    
    charger_concours()