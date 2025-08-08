import customtkinter
from tkinter import messagebox
import tkinter as tk
from PIL import Image, ImageTk  # ✅ Import ajouté pour les images
import os
from db.database import connect_db
from utils.hashing import check_password
from gui.dashboard import afficher_dashboard
import time
import threading

# Configuration apparence moderne
customtkinter.set_appearance_mode("light")
customtkinter.set_default_color_theme("blue")

class ConnexionUM5Premium:
    def __init__(self):
        self.tentatives_connexion = 0
        self.max_tentatives = 3
        self.duree_verrouillage = 30
        self.est_verrouille = False
        self.mot_passe_visible = False
        self.configurer_interface_premium()
    
    def charger_image_logo(self):
        """✅ Charger et redimensionner l'image du logo"""
        try:
            # ✅ MODIFIEZ CES CHEMINS AVEC VOS CHEMINS D'IMAGE
            chemins_possibles = [
                "assets/logo_um5.png",           # Dossier assets
                "images/logo_um5.png",           # Dossier images  
                "logo_um5.png",                  # Racine du projet
                "resources/logo_um5.png",        # Dossier resources
                "gui/assets/logo_um5.png",       # Dans gui/assets
                "logo.png",                      # Nom simple
                "um5_logo.png",                  # Alternative
            ]
            
            image_path = None
            for chemin in chemins_possibles:
                if os.path.exists(chemin):
                    image_path = chemin
                    break
            
            if image_path:
                # Charger et redimensionner l'image
                image_pil = Image.open(image_path)
                
                # Redimensionner à 80x80 pixels avec qualité optimale
                image_resized = image_pil.resize((80, 80), Image.Resampling.LANCZOS)
                
                # Convertir pour CustomTkinter
                return customtkinter.CTkImage(
                    light_image=image_resized,
                    dark_image=image_resized,
                    size=(80, 80)
                )
            else:
                print("⚠️ Image du logo non trouvée dans les chemins spécifiés")
                print(f"Dossier actuel: {os.getcwd()}")
                return None
                
        except Exception as e:
            print(f"❌ Erreur lors du chargement de l'image: {e}")
            return None
    
    def configurer_interface_premium(self):
        """Configuration interface premium moderne"""
        # Fenêtre principale avec dimensions optimales
        self.fenetre = customtkinter.CTk()
        self.fenetre.geometry("1920x1080")
        self.fenetre.title("UM5 - Gestion des Concours")
        self.fenetre.resizable(True, True)
        
        # Centrage parfait
        self.centrer_fenetre()
        
        # Configuration couleurs premium
        self.couleurs = {
            "primaire": "#1E3A8A",      # Bleu professionnel
            "secondaire": "#3B82F6",    # Bleu clair
            "accent": "#10B981",        # Vert succès
            "surface": "#F8FAFC",       # Gris très clair
            "surface_dark": "#1E293B",  # Gris foncé
            "texte": "#1F2937",         # Gris texte
            "texte_light": "#6B7280",   # Gris clair
            "danger": "#EF4444",        # Rouge erreur
            "warning": "#F59E0B"        # Orange avertissement
        }
        
        # Container principal avec dégradé
        self.container_principal = customtkinter.CTkFrame(
            self.fenetre,
            fg_color=("white", "#0F172A"),
            corner_radius=0
        )
        self.container_principal.pack(fill="both", expand=True)
        
        # Création des sections
        self.creer_header_premium()
        self.creer_formulaire_premium()
        self.creer_footer_premium()
    
    def centrer_fenetre(self):
        """Centrage optimal de la fenêtre"""
        self.fenetre.update_idletasks()
        largeur = 600
        hauteur = 800
        x = (self.fenetre.winfo_screenwidth() // 2) - (largeur // 2)
        y = (self.fenetre.winfo_screenheight() // 2) - (hauteur // 2)
        self.fenetre.geometry(f'{largeur}x{hauteur}+{x}+{y}')
    
    def creer_header_premium(self):
        """✅ Header avec image ou emoji de fallback"""
        # Header avec dégradé bleu
        header_frame = customtkinter.CTkFrame(
            self.container_principal,
            fg_color=self.couleurs["primaire"],
            corner_radius=0,
            height=220
        )
        header_frame.pack(fill="x", padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Conteneur logo et titre
        logo_container = customtkinter.CTkFrame(
            header_frame,
            fg_color="transparent"
        )
        logo_container.pack(expand=True, fill="both")
        
        # ✅ Chargement de l'image du logo
        logo_image = self.charger_image_logo()
        
        if logo_image:
            # ✅ OPTION 1: Utiliser l'image chargée
            logo_frame = customtkinter.CTkFrame(
                logo_container,
                fg_color="transparent",  # Transparent pour laisser voir l'image
                corner_radius=50,
                width=100,
                height=100
            )
            logo_frame.pack(pady=(25, 15))
            logo_frame.pack_propagate(False)
            
            # Label avec image
            logo_label = customtkinter.CTkLabel(
                logo_frame,
                image=logo_image,
                text=""  # Pas de texte, juste l'image
            )
            logo_label.pack(expand=True)
            
        else:
            # ✅ OPTION 2: Fallback avec emoji si image non trouvée
            logo_frame = customtkinter.CTkFrame(
                logo_container,
                fg_color=("white", "white"),
                corner_radius=50,
                width=100,
                height=100
            )
            logo_frame.pack(pady=(25, 15))
            logo_frame.pack_propagate(False)
            
            # Icône université dans cercle blanc (fallback)
            logo_icon = customtkinter.CTkLabel(
                logo_frame,
                text="🎓",
                font=("Arial", 50),
                text_color=self.couleurs["primaire"]
            )
            logo_icon.pack(expand=True)
        
        # Titre UM5
        titre_um5 = customtkinter.CTkLabel(
            logo_container,
            text="UM5",
            font=("Arial", 28, "bold"),
            text_color="white"
        )
        titre_um5.pack(pady=(0, 8))
        
        # Sous-titre
        sous_titre = customtkinter.CTkLabel(
            logo_container,
            text="GESTION DES CONCOURS",
            font=("Arial", 18, "bold"),
            text_color="#E2E8F0"
        )
        sous_titre.pack(pady=(0, 25))
    
    def creer_formulaire_premium(self):
        """Formulaire de connexion moderne"""
        # Container formulaire avec ombre
        form_container = customtkinter.CTkFrame(
            self.container_principal,
            fg_color=("white", "#1E293B"),
            corner_radius=20,
            border_width=1,
            border_color=("#E5E7EB", "#374151")
        )
        form_container.pack(pady=30, padx=50, fill="both", expand=True)
        
        # Titre formulaire
        titre_form = customtkinter.CTkLabel(
            form_container,
            text="🔐 ACCÈS ADMINISTRATEUR",
            font=("Arial", 22, "bold"),
            text_color=(self.couleurs["primaire"], "#3B82F6")
        )
        titre_form.pack(pady=(40, 35))
        
        # Container champs
        champs_container = customtkinter.CTkFrame(
            form_container,
            fg_color="transparent"
        )
        champs_container.pack(padx=50, fill="x")
        
        # Champ utilisateur premium
        self.creer_champ_utilisateur_premium(champs_container)
        
        # Champ mot de passe premium
        self.creer_champ_motpasse_premium(champs_container)
        
        # Zone statut
        self.label_statut = customtkinter.CTkLabel(
            champs_container,
            text="",
            font=("Arial", 13),
            text_color=self.couleurs["danger"],
            wraplength=400,
            justify="center"
        )
        self.label_statut.pack(pady=(20, 10))
        
        # Bouton connexion premium
        self.creer_bouton_connexion_premium(champs_container)
        
        # Indicateur chargement
        self.label_chargement = customtkinter.CTkLabel(
            champs_container,
            text="",
            font=("Arial", 12),
            text_color=self.couleurs["texte_light"]
        )
        self.label_chargement.pack(pady=(10, 30))
        
        # Info sécurité
        self.creer_info_securite(form_container)
    
    def creer_champ_utilisateur_premium(self, parent):
        """Champ utilisateur avec design premium"""
        # Container champ
        user_container = customtkinter.CTkFrame(parent, fg_color="transparent")
        user_container.pack(fill="x", pady=(0, 25))
        
        # Label avec icône
        user_label = customtkinter.CTkLabel(
            user_container,
            text="👤 Nom d'utilisateur",
            font=("Arial", 15, "bold"),
            text_color=(self.couleurs["texte"], "#E2E8F0"),
            anchor="w"
        )
        user_label.pack(fill="x", pady=(0, 10))
        
        # Champ de saisie premium
        self.entry_username = customtkinter.CTkEntry(
            user_container,
            placeholder_text="Entrez votre identifiant",
            font=("Arial", 14),
            height=50,
            corner_radius=12,
            border_width=2,
            fg_color=("#FFFFFF", "#2D3748"),
            border_color=("#E5E7EB", "#4A5568"),
            text_color=(self.couleurs["texte"], "white"),
            placeholder_text_color=("#9CA3AF", "#A0AEC0")
        )
        self.entry_username.pack(fill="x")
        
        # Effets focus
        self.entry_username.bind("<FocusIn>", lambda e: self.entry_username.configure(
            border_color=(self.couleurs["secondaire"], "#60A5FA")
        ))
        self.entry_username.bind("<FocusOut>", lambda e: self.entry_username.configure(
            border_color=("#E5E7EB", "#4A5568")
        ))
        self.entry_username.bind("<Return>", lambda e: self.gerer_connexion())
    
    def creer_champ_motpasse_premium(self, parent):
        """Champ mot de passe avec toggle visibilité"""
        # Container champ
        pass_container = customtkinter.CTkFrame(parent, fg_color="transparent")
        pass_container.pack(fill="x", pady=(0, 25))
        
        # Label
        pass_label = customtkinter.CTkLabel(
            pass_container,
            text="🔒 Mot de passe",
            font=("Arial", 15, "bold"),
            text_color=(self.couleurs["texte"], "#E2E8F0"),
            anchor="w"
        )
        pass_label.pack(fill="x", pady=(0, 10))
        
        # Container champ + bouton
        pass_input_container = customtkinter.CTkFrame(pass_container, fg_color="transparent")
        pass_input_container.pack(fill="x")
        
        # Champ mot de passe
        self.entry_password = customtkinter.CTkEntry(
            pass_input_container,
            placeholder_text="Entrez votre mot de passe",
            font=("Arial", 14),
            height=50,
            corner_radius=12,
            border_width=2,
            show="●",
            fg_color=("#FFFFFF", "#2D3748"),
            border_color=("#E5E7EB", "#4A5568"),
            text_color=(self.couleurs["texte"], "white"),
            placeholder_text_color=("#9CA3AF", "#A0AEC0")
        )
        self.entry_password.pack(side="left", fill="x", expand=True, padx=(0, 15))
        
        # Bouton toggle visibilité premium
        self.btn_toggle_password = customtkinter.CTkButton(
            pass_input_container,
            text="👁",
            width=60,
            height=50,
            corner_radius=12,
            command=self.toggle_password_visibility,
            fg_color=("#F3F4F6", "#4A5568"),
            hover_color=("#E5E7EB", "#5A6578"),
            text_color=(self.couleurs["texte"], "white"),
            font=("Arial", 16)
        )
        self.btn_toggle_password.pack(side="right")
        
        # Effets focus
        self.entry_password.bind("<FocusIn>", lambda e: self.entry_password.configure(
            border_color=(self.couleurs["secondaire"], "#60A5FA")
        ))
        self.entry_password.bind("<FocusOut>", lambda e: self.entry_password.configure(
            border_color=("#E5E7EB", "#4A5568")
        ))
        self.entry_password.bind("<Return>", lambda e: self.gerer_connexion())
    
    def toggle_password_visibility(self):
        """Basculer visibilité mot de passe"""
        if self.mot_passe_visible:
            self.entry_password.configure(show="●")
            self.btn_toggle_password.configure(text="👁")
            self.mot_passe_visible = False
        else:
            self.entry_password.configure(show="")
            self.btn_toggle_password.configure(text="🙈")
            self.mot_passe_visible = True
    
    def creer_bouton_connexion_premium(self, parent):
        """Bouton de connexion premium avec animations"""
        self.btn_connexion = customtkinter.CTkButton(
            parent,
            text="SE CONNECTER",
            font=("Arial", 16, "bold"),
            height=60,
            corner_radius=15,
            command=self.gerer_connexion,
            fg_color=(self.couleurs["primaire"], "#2563EB"),
            hover_color=("#1E40AF", "#1D4ED8"),
            text_color="white",
            border_width=0,
            cursor="hand2"
        )
        self.btn_connexion.pack(fill="x", pady=(30, 0))
    
    def creer_info_securite(self, parent):
        """Zone d'information sécurité premium"""
        security_frame = customtkinter.CTkFrame(
            parent,
            fg_color=("#F0F9FF", "#1E3A8A"),
            corner_radius=15,
            border_width=1,
            border_color=("#BFDBFE", "#3B82F6")
        )
        security_frame.pack(fill="x", padx=50, pady=(20, 40))
        
        # Icône sécurité
        security_icon = customtkinter.CTkLabel(
            security_frame,
            text="🛡️",
            font=("Arial", 24)
        )
        security_icon.pack(pady=(20, 10))
        
        # Texte sécurité
        security_text = customtkinter.CTkLabel(
            security_frame,
            text="Connexion Sécurisée SSL/TLS\nAccès Réservé au Personnel Autorisé UM5",
            font=("Arial", 12),
            text_color=(self.couleurs["texte_light"], "#E2E8F0"),
            justify="center"
        )
        security_text.pack(pady=(0, 20))
    
    def creer_footer_premium(self):
        """Footer premium"""
        footer_frame = customtkinter.CTkFrame(
            self.container_principal,
            fg_color=("#F8FAFC", "#0F172A"),
            corner_radius=0,
            height=70
        )
        footer_frame.pack(side="bottom", fill="x")
        footer_frame.pack_propagate(False)
        
        footer_text = customtkinter.CTkLabel(
            footer_frame,
            text="© 2025 Université Mohammed V - Système de Gestion des Concours | v2.5.0",
            font=("Arial", 11),
            text_color=(self.couleurs["texte_light"], "#64748B")
        )
        footer_text.pack(expand=True)
    
    def valider_saisies(self):
        """Validation des entrées utilisateur"""
        username = self.entry_username.get().strip()
        password = self.entry_password.get().strip()
        
        self.afficher_statut("", "normal")
        
        if not username:
            self.afficher_statut("⚠️ Veuillez saisir votre nom d'utilisateur", "erreur")
            self.entry_username.focus()
            return False
        
        if not password:
            self.afficher_statut("⚠️ Veuillez saisir votre mot de passe", "erreur")
            self.entry_password.focus()
            return False
        
        if len(username) < 3:
            self.afficher_statut("⚠️ Le nom d'utilisateur doit contenir au moins 3 caractères", "erreur")
            return False
        
        if len(password) < 6:
            self.afficher_statut("⚠️ Le mot de passe doit contenir au moins 6 caractères", "erreur")
            return False
        
        if self.est_verrouille:
            self.afficher_statut("🔒 Compte temporairement verrouillé", "erreur")
            return False
        
        return True
    
    def afficher_statut(self, message, type_msg="normal"):
        """Afficher message de statut avec couleurs"""
        couleurs_msg = {
            "erreur": self.couleurs["danger"],
            "succes": self.couleurs["accent"],
            "avertissement": self.couleurs["warning"],
            "normal": (self.couleurs["texte_light"], "#64748B")
        }
        
        self.label_statut.configure(
            text=message, 
            text_color=couleurs_msg.get(type_msg, couleurs_msg["normal"])
        )
    
    def afficher_chargement(self, activer=True):
        """Afficher état de chargement"""
        if activer:
            self.label_chargement.configure(text="⏳ Authentification en cours...")
            self.btn_connexion.configure(
                state="disabled",
                text="AUTHENTIFICATION...",
                fg_color=("#9CA3AF", "#6B7280")
            )
        else:
            self.label_chargement.configure(text="")
            self.btn_connexion.configure(
                state="normal",
                text="SE CONNECTER",
                fg_color=(self.couleurs["primaire"], "#2563EB")
            )
    
    def gerer_connexion(self):
        """Gérer processus de connexion"""
        if not self.valider_saisies():
            return
        
        username = self.entry_username.get().strip()
        password = self.entry_password.get().strip()
        
        self.afficher_chargement(True)
        
        # Authentification en thread
        thread_auth = threading.Thread(
            target=self.authentifier_utilisateur,
            args=(username, password),
            daemon=True
        )
        thread_auth.start()
    
    def authentifier_utilisateur(self, username, password):
        """Authentification corrigée - recherche par username uniquement"""
        try:
            time.sleep(1.2)
            
            admin = self.obtenir_admin_par_username(username)
            
            if admin and check_password(password, admin["password"]):
                self.enregistrer_session_admin(admin)
                self.tentatives_connexion = 0
                self.fenetre.after(0, self.succes_connexion, admin)
            else:
                self.tentatives_connexion += 1
                self.fenetre.after(0, self.echec_connexion)
                
        except Exception as erreur:
            self.fenetre.after(0, self.erreur_base_donnees, str(erreur))
    
    def obtenir_admin_par_username(self, username):
        """Recherche admin par username SEULEMENT"""
        conn = None
        try:
            conn = connect_db()
            cursor = conn.cursor(dictionary=True)
            
            requete = "SELECT * FROM admin WHERE username = %s"
            cursor.execute(requete, (username,))
            resultat = cursor.fetchone()
            
            return resultat
            
        except Exception as e:
            raise e
        finally:
            if conn:
                conn.close()
    
    def enregistrer_session_admin(self, admin):
        """Enregistrer session administrateur"""
        try:
            conn = connect_db()
            if conn is None:
                return
                
            cursor = conn.cursor()
            
            try:
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS sessions_admin (
                        id_session INT AUTO_INCREMENT PRIMARY KEY,
                        id_admin INT,
                        nom_admin VARCHAR(255),
                        username VARCHAR(255),
                        role VARCHAR(50),
                        date_connexion DATETIME,
                        statut VARCHAR(20) DEFAULT 'actif'
                    )
                """)
                
                cursor.execute("""
                    INSERT INTO sessions_admin (id_admin, nom_admin, username, role, date_connexion, statut)
                    VALUES (%s, %s, %s, %s, NOW(), 'actif')
                """, (
                    admin["id_admin"],
                    admin.get("nom_admin", admin["username"]),
                    admin["username"],
                    admin.get("role", "admin")
                ))
                
                conn.commit()
                
            except Exception as e:
                try:
                    cursor.execute("""
                        UPDATE admin SET derniere_connexion = NOW() 
                        WHERE id_admin = %s
                    """, (admin["id_admin"],))
                    conn.commit()
                except:
                    pass
            
            conn.close()
            
        except Exception as e:
            print(f"Erreur session: {e}")
    
    def succes_connexion(self, admin):
        """Gérer succès connexion"""
        self.afficher_chargement(False)
        nom_affichage = admin.get("nom_admin", admin.get("nom_complet", admin["username"]))
        self.afficher_statut(f"✅ Connexion réussie ! Bienvenue {nom_affichage}", "succes")
        
        def rediriger():
            time.sleep(1.8)
            self.fenetre.after(0, self.rediriger_dashboard, admin)
        
        threading.Thread(target=rediriger, daemon=True).start()
    
    def rediriger_dashboard(self, admin):
        """Redirection vers dashboard"""
        self.fenetre.destroy()
        
        admin_data = {
            "id": admin["id_admin"],
            "username": admin["username"],
            "nom_admin": admin.get("nom_admin", admin.get("nom_complet", admin["username"])),
            "role": admin.get("role", "admin"),
            "date_connexion": time.time()
        }
        
        afficher_dashboard(admin_data)
    
    def echec_connexion(self):
        """Gérer échec connexion"""
        self.afficher_chargement(False)
        
        tentatives_restantes = self.max_tentatives - self.tentatives_connexion
        
        if self.tentatives_connexion >= self.max_tentatives:
            self.est_verrouille = True
            self.afficher_statut(f"🚫 Compte verrouillé pendant {self.duree_verrouillage} secondes", "erreur")
            self.btn_connexion.configure(state="disabled")
            
            def deverrouiller():
                time.sleep(self.duree_verrouillage)
                self.fenetre.after(0, self.deverrouiller_compte)
            
            threading.Thread(target=deverrouiller, daemon=True).start()
        else:
            self.afficher_statut(f"❌ Identifiants incorrects ({tentatives_restantes} tentatives restantes)", "erreur")
        
        self.entry_password.delete(0, 'end')
    
    def deverrouiller_compte(self):
        """Déverrouiller compte"""
        self.est_verrouille = False
        self.tentatives_connexion = 0
        self.btn_connexion.configure(state="normal")
        self.afficher_statut("🔓 Compte déverrouillé. Veuillez réessayer.", "avertissement")
    
    def erreur_base_donnees(self, message_erreur):
        """Gérer erreurs base de données"""
        self.afficher_chargement(False)
        self.afficher_statut("🔌 Erreur de connexion à la base de données", "erreur")
        messagebox.showerror(
            "Erreur Système",
            f"Impossible de se connecter à la base de données.\n\nErreur: {message_erreur}\n\nContactez le support technique."
        )
    
    def executer(self):
        """Lancer l'application"""
        self.fenetre.mainloop()

# Fonction principale
def afficher_login():
    """Lancer interface de connexion UM5 Premium"""
    app = ConnexionUM5Premium()
    app.executer()

# Exécution directe
if __name__ == "__main__":
    afficher_login()