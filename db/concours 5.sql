import customtkinter
from tkinter import messagebox, simpledialog
from tkcalendar import DateEntry
import tkinter as tk
from db.database import connect_db
from datetime import datetime
import getpass
import os
import re

def afficher_concours(contenu_frame, current_admin=None):
    """Interface moderne pour la gestion des concours avec calendrier"""

    # Clear existing content
    for widget in contenu_frame.winfo_children():
        widget.destroy()

    # Configuration des sous-catégories
    sous_categories = {
        "Technicien": ["Technicien 4e grade", "Technicien 3e grade"],
        "Administrateur": ["3e grade (Licence)", "2e grade (Master)"],
        "Ingénieur": ["Ingénieur 1er grade"]
    }

    # Variables
    id_modif = []
    etablissements = []
    specialites = []
    date_widgets = {}
    concours_data = []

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
                "has_updated_at": "updated_at" in available_columns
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

    def ouvrir_calendrier(widget_date, titre="📅 Choisir une date"):
        """📅 Ouvre un calendrier intégré directement sous le bouton"""
        # Vérifier si un calendrier est déjà affiché
        if hasattr(ouvrir_calendrier, 'cal_frame') and ouvrir_calendrier.cal_frame.winfo_exists():
            ouvrir_calendrier.cal_frame.destroy()
        
        def on_date_select():
            date_selectionnee = cal.get_date()
            widget_date.delete(0, "end")
            widget_date.insert(0, date_selectionnee.strftime('%Y-%m-%d'))
            ouvrir_calendrier.cal_frame.destroy()
        
        # Créer le frame du calendrier directement dans le widget parent
        parent_widget = widget_date.master.master  # Remonter au parent contenant
        
        ouvrir_calendrier.cal_frame = customtkinter.CTkFrame(
            parent_widget,
            fg_color=("lightblue", "darkblue"),
            corner_radius=15
        )
        # Pack directement après le widget de date
        ouvrir_calendrier.cal_frame.pack(fill="x", pady=(5, 10))
        
        # Titre du calendrier
        customtkinter.CTkLabel(
            ouvrir_calendrier.cal_frame,
            text=titre,
            font=("Arial", 16, "bold"),
            text_color="white"
        ).pack(pady=(15, 10))
        
        # Calendrier
        cal = DateEntry(
            ouvrir_calendrier.cal_frame,
            width=12,
            background='darkblue',
            foreground='white',
            borderwidth=2,
            year=datetime.now().year,
            month=datetime.now().month,
            day=datetime.now().day,
            date_pattern='yyyy-mm-dd'
        )
        cal.pack(pady=10)
        
        # Boutons
        btn_frame = customtkinter.CTkFrame(ouvrir_calendrier.cal_frame, fg_color="transparent")
        btn_frame.pack(pady=15)
        
        customtkinter.CTkButton(
            btn_frame,
            text="✅ Sélectionner",
            font=("Arial", 12, "bold"),
            fg_color="green",
            hover_color="darkgreen",
            width=120,
            height=35,
            command=on_date_select
        ).pack(side="left", padx=5)
        
        customtkinter.CTkButton(
            btn_frame,
            text="❌ Annuler",
            font=("Arial", 12, "bold"),
            fg_color="red",
            hover_color="darkred",
            width=120,
            height=35,
            command=lambda: ouvrir_calendrier.cal_frame.destroy()
        ).pack(side="left", padx=5)

    def gerer_affichage_dates(choice=None):
        """🔄 Gère l'affichage des champs de dates avec boutons calendrier"""
        type_concours = type_combobox.get()
        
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
            # Frame pour date écrit
            ecrit_frame = customtkinter.CTkFrame(dates_container, fg_color="transparent")
            ecrit_frame.pack(side="left", fill="x", expand=True, padx=(0, 15))
            
            date_widgets['entry_date_ecrit'] = customtkinter.CTkEntry(
                ecrit_frame,
                placeholder_text="📅 Date Écrit (YYYY-MM-DD)",
                font=("Arial", 13),
                height=40,
                corner_radius=10
            )
            date_widgets['entry_date_ecrit'].pack(side="left", fill="x", expand=True, padx=(0, 10))
            
            date_widgets['btn_cal_ecrit'] = customtkinter.CTkButton(
                ecrit_frame,
                text="📅",
                font=("Arial", 14, "bold"),
                width=50,
                height=40,
                corner_radius=10,
                fg_color=("blue", "darkblue"),
                command=lambda: ouvrir_calendrier(date_widgets['entry_date_ecrit'], "📅 Date Écrit")
            )
            date_widgets['btn_cal_ecrit'].pack(side="right")
            
        elif type_concours == "Oral":
            # Frame pour date oral
            oral_frame = customtkinter.CTkFrame(dates_container, fg_color="transparent")
            oral_frame.pack(side="left", fill="x", expand=True, padx=(0, 15))
            
            date_widgets['entry_date_oral'] = customtkinter.CTkEntry(
                oral_frame,
                placeholder_text="🎤 Date Oral (YYYY-MM-DD)",
                font=("Arial", 13),
                height=40,
                corner_radius=10
            )
            date_widgets['entry_date_oral'].pack(side="left", fill="x", expand=True, padx=(0, 10))
            
            date_widgets['btn_cal_oral'] = customtkinter.CTkButton(
                oral_frame,
                text="📅",
                font=("Arial", 14, "bold"),
                width=50,
                height=40,
                corner_radius=10,
                fg_color=("blue", "darkblue"),
                command=lambda: ouvrir_calendrier(date_widgets['entry_date_oral'], "📅 Date Oral")
            )
            date_widgets['btn_cal_oral'].pack(side="right")
            
        elif type_concours == "Écrit + Oral":
            # Frame pour date écrit
            ecrit_frame = customtkinter.CTkFrame(dates_container, fg_color="transparent")
            ecrit_frame.pack(side="left", padx=(0, 10))
            
            date_widgets['entry_date_ecrit'] = customtkinter.CTkEntry(
                ecrit_frame,
                placeholder_text="📅 Date Écrit (YYYY-MM-DD)",
                font=("Arial", 13),
                height=40,
                width=250,
                corner_radius=10
            )
            date_widgets['entry_date_ecrit'].pack(side="left", padx=(0, 5))
            
            date_widgets['btn_cal_ecrit'] = customtkinter.CTkButton(
                ecrit_frame,
                text="📅",
                font=("Arial", 14, "bold"),
                width=50,
                height=40,
                corner_radius=10,
                fg_color=("blue", "darkblue"),
                command=lambda: ouvrir_calendrier(date_widgets['entry_date_ecrit'], "📅 Date Écrit")
            )
            date_widgets['btn_cal_ecrit'].pack(side="right")
            
            # Frame pour date oral
            oral_frame = customtkinter.CTkFrame(dates_container, fg_color="transparent")
            oral_frame.pack(side="left", padx=(0, 15))
            
            date_widgets['entry_date_oral'] = customtkinter.CTkEntry(
                oral_frame,
                placeholder_text="🎤 Date Oral (YYYY-MM-DD)",
                font=("Arial", 13),
                height=40,
                width=250,
                corner_radius=10
            )
            date_widgets['entry_date_oral'].pack(side="left", padx=(0, 5))
            
            date_widgets['btn_cal_oral'] = customtkinter.CTkButton(
                oral_frame,
                text="📅",
                font=("Arial", 14, "bold"),
                width=50,
                height=40,
                corner_radius=10,
                fg_color=("blue", "darkblue"),
                command=lambda: ouvrir_calendrier(date_widgets['entry_date_oral'], "📅 Date Oral")
            )
            date_widgets['btn_cal_oral'].pack(side="right")

    # === FONCTIONS DE VALIDATION ET BD ===

    def valider_champs():
        """Valide les champs obligatoires"""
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
            if not date_ecrit:
                messagebox.showwarning("⚠ Date requise", "Veuillez saisir la date de l'écrit.")
                return False
            
            try:
                datetime.strptime(date_ecrit, '%Y-%m-%d')
                dates_info['date_ecrit'] = date_ecrit
                dates_info['date_oral'] = None
            except ValueError:
                messagebox.showerror("❌ Format invalide", "Format de date : YYYY-MM-DD")
                return False
                
        elif type_concours == "Oral":
            if 'entry_date_oral' not in date_widgets:
                messagebox.showerror("❌ Erreur", "Champ date oral non trouvé.")
                return False
                
            date_oral = date_widgets['entry_date_oral'].get().strip()
            if not date_oral:
                messagebox.showwarning("⚠ Date requise", "Veuillez saisir la date de l'oral.")
                return False
            
            try:
                datetime.strptime(date_oral, '%Y-%m-%d')
                dates_info['date_ecrit'] = None
                dates_info['date_oral'] = date_oral
            except ValueError:
                messagebox.showerror("❌ Format invalide", "Format de date : YYYY-MM-DD")
                return False
                
        elif type_concours == "Écrit + Oral":
            if 'entry_date_ecrit' not in date_widgets or 'entry_date_oral' not in date_widgets:
                messagebox.showerror("❌ Erreur", "Champs de dates non trouvés.")
                return False
                
            date_ecrit = date_widgets['entry_date_ecrit'].get().strip()
            date_oral = date_widgets['entry_date_oral'].get().strip()
            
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
            except ValueError:
                messagebox.showerror("❌ Format invalide", "Format des dates : YYYY-MM-DD")
                return False
        
        valider_champs.dates_info = dates_info
        return True

    def construire_requete_insertion(bd_structure):
        """🔧 Construit la requête d'insertion selon la structure de votre BD"""
        base_fields = [
            "titre", "date_ecrit", "date_oral", "description", "type_concours",
            "nb_candidats", "local", "id_sous_categorie", "id_etablissement"
        ]
        
        base_placeholders = ["%s"] * len(base_fields)
        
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
        """🔧 Construit la requête de mise à jour selon la structure de votre BD"""
        base_fields = [
            "titre=%s", "date_ecrit=%s", "date_oral=%s", "description=%s", 
            "type_concours=%s", "nb_candidats=%s", "local=%s", "id_sous_categorie=%s", 
            "id_etablissement=%s"
        ]
        
        field_names = [
            "titre", "date_ecrit", "date_oral", "description", "type_concours",
            "nb_candidats", "local", "id_sous_categorie", "id_etablissement"
        ]
        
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
        """🔧 Construit la requête SELECT selon la structure de votre BD - CORRIGÉE"""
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
        """✅ Ajoute ou modifie un concours avec nom d'admin automatique"""
        if not valider_champs():
            return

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

        try:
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
        """📊 Charge et affiche la liste des concours"""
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

            concours_data = rows  # Stocker les données
            afficher_concours_liste(concours_data)

        except Exception as e:
            messagebox.showerror("❌ Erreur", f"Erreur lors du chargement des concours : {str(e)}")

    def afficher_concours_liste(concours_list):
        """📊 Affiche la liste des concours"""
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
                text="📋 Aucun concours trouvé\n\n➕ Ajoutez votre premier concours ci-dessus",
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
            text=f"📊 Total des concours: {len(concours_list)}",
            font=("Arial", 14, "bold"),
            text_color="white"
        ).pack(pady=15)

        # Créer les cartes de concours
        for index, row in enumerate(concours_list, start=1):
            create_concours_card(row, index)

    def create_concours_card(row, index):
        """Crée une carte pour afficher un concours"""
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
        icon = type_icons.get(row[5], "🎓")
        
        customtkinter.CTkLabel(
            header_frame,
            text=f"{icon} Concours #{index:03d} - {row[1]}",
            font=("Arial", 16, "bold"),
            text_color="white"
        ).pack(pady=12)

        # Corps de la carte
        content_frame = customtkinter.CTkFrame(carte, fg_color="transparent")
        content_frame.pack(fill="x", padx=15, pady=(0, 15))

        # Informations principales
        info_frame = customtkinter.CTkFrame(content_frame, fg_color="transparent")
        info_frame.pack(fill="x", pady=10)

        # Données en colonnes
        columns_data = [
            [
                ("📝 Type", row[5]),
                ("👥 Candidats", str(row[7]) if row[7] else "Non spécifié")
            ],
            [
                ("🎯 Spécialité", row[10] if len(row) > 10 else "Non spécifiée"),
                ("📍 Local", row[8] or "Non spécifié")
            ],
            [
                ("🏷 Catégorie", row[6] if len(row) > 6 else "Non spécifiée"),
                ("📋 Sous-cat.", row[9] if len(row) > 9 else "Non spécifiée")
            ],
            [
                ("🏫 Établissement", row[13] if len(row) > 13 else "Non spécifié"),
                ("👤 Créé par", row[11] if len(row) > 11 else "Système")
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
            command=lambda i=id_concours, t=row[1]: supprimer_concours(i, t)
        ).pack(side="left")

    def charger_pour_modification(row):
        """Charge les données pour modification"""
        id_modif.clear()
        id_modif.append(row[0])
        
        entry_titre.delete(0, "end")
        entry_titre.insert(0, row[1])
        
        desc_textbox.delete("1.0", "end")
        desc_textbox.insert("1.0", row[4] or "")
        
        type_combobox.set(row[5])
        gerer_affichage_dates()
        
        if row[5] == "Écrit" and 'entry_date_ecrit' in date_widgets and row[2]:
            date_widgets['entry_date_ecrit'].delete(0, "end")
            date_widgets['entry_date_ecrit'].insert(0, str(row[2]))
        elif row[5] == "Oral" and 'entry_date_oral' in date_widgets and row[3]:
            date_widgets['entry_date_oral'].delete(0, "end")
            date_widgets['entry_date_oral'].insert(0, str(row[3]))
        elif row[5] == "Écrit + Oral":
            if 'entry_date_ecrit' in date_widgets and row[2]:
                date_widgets['entry_date_ecrit'].delete(0, "end")
                date_widgets['entry_date_ecrit'].insert(0, str(row[2]))
            if 'entry_date_oral' in date_widgets and row[3]:
                date_widgets['entry_date_oral'].delete(0, "end")
                date_widgets['entry_date_oral'].insert(0, str(row[3]))
        
        if len(row) > 6 and row[6]:
            categorie_combobox.set(row[6])
            mettre_a_jour_sous_categorie()
        if len(row) > 9 and row[9]:
            sous_combobox.set(row[9])
        
        entry_nb.delete(0, "end")
        entry_nb.insert(0, str(row[7]) if len(row) > 7 and row[7] else "0")
        entry_local.delete(0, "end")
        entry_local.insert(0, row[8] if len(row) > 8 and row[8] else "")
        
        if len(row) > 13 and row[13]:
            etablissement_combobox.set(row[13])
        if len(row) > 10 and row[10]:
            specialite_combobox.set(row[10])
        
        bouton_ajouter.configure(text="💾 Modifier")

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
        """Reset du formulaire"""
        entry_titre.delete(0, "end")
        desc_textbox.delete("1.0", "end")
        entry_nb.delete(0, "end")
        entry_local.delete(0, "end")
        
        type_combobox.set("Écrit")
        gerer_affichage_dates()
        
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

    # === INTERFACE UTILISATEUR ===

    # Chargement initial des données
    etablissements_names = charger_etablissements()
    specialites_names = charger_specialites()

    # Header simplifié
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

    # Formulaire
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
        command=gerer_affichage_dates,
        state="readonly"
    )
    type_combobox.set("Écrit")
    type_combobox.pack(side="left", padx=(0, 15))

    specialite_combobox = customtkinter.CTkComboBox(
        type_row,
        values=["🎯 Sélectionner une spécialité..."] + specialites_names + ["➕ Ajouter nouvelle..."],
        font=("Arial", 13),
        height=45,
        corner_radius=12,
        command=gerer_selection_specialite,
        state="readonly"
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
        width=200,
        corner_radius=12,
        command=mettre_a_jour_sous_categorie,
        state="readonly"
    )
    categorie_combobox.set("Technicien")
    categorie_combobox.pack(side="left", padx=(0, 15))

    sous_combobox = customtkinter.CTkComboBox(
        row3,
        values=sous_categories["Technicien"],
        font=("Arial", 13),
        height=45,
        width=280,
        corner_radius=12,
        state="readonly"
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
        corner_radius=12,
        state="readonly"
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

    # Initialiser dates avec calendriers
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
    bouton_reset.pack(side="left")

    # Liste des concours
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

    # Frame scrollable
    concours_list_frame = customtkinter.CTkScrollableFrame(
        contenu_frame,
        fg_color="transparent",
        height=500,
        corner_radius=15
    )
    concours_list_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    # Charger les données initiales
    charger_concours()