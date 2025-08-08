import customtkinter
import mysql.connector
from tkinter import messagebox
import threading
from datetime import datetime, time
from db.database import connect_db
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
import pandas as pd
import os
from pathlib import Path

def afficher_affectation(parent_frame):
    """Affiche l'interface d'affectation automatique"""
    app = AffectationInterface(parent_frame)
    app.create_interface()

class AffectationInterface:
    def get_export_directory(self):
        """Créer et retourner le répertoire d'exportation"""
        try:
            export_dir = Path.home() / "Desktop" / "Exports_Affectations"
            export_dir.mkdir(parents=True, exist_ok=True)
            return export_dir
        except Exception as e:
            print(f"Erreur création répertoire: {e}")

            return Path.cwd()
        
    def __init__(self, parent_frame):
        self.parent_frame = parent_frame
        self.selected_concours = None
        self.selected_departement = None
        self.selected_type = None
        self.concours_data = {}
        self.etablissement_info = {}
        self.departements = []
        self.salles_disponibles = []
    def force_update_display(self):
        """Forcer la mise à jour de l'affichage"""
        self.parent_frame.update_idletasks()
        self.main_scroll.update_idletasks()
        
        self.parent_frame.after(50, lambda: self.main_scroll.update_idletasks())
        self.parent_frame.after(100, lambda: self.parent_frame.update_idletasks())

        # Recalculer la taille du scroll
        try:
            self.main_scroll._parent_canvas.configure(scrollregion=self.main_scroll._parent_canvas.bbox("all"))
        except:
            pass  
    
    def create_interface(self):
        """Créer l'interface principale d'affectation"""
        # Configuration du scroll principal
        self.main_scroll = customtkinter.CTkScrollableFrame(
            self.parent_frame,
            fg_color="transparent",
            height=600,
            scrollbar_button_color="gray",
            scrollbar_button_hover_color="darkgray"
        )
        self.main_scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Section d'information
        self.create_info_section(self.main_scroll)
        
        # Étapes d'affectation
        self.create_steps_section(self.main_scroll)
        
        # Zone de résultats
        self.create_results_section(self.main_scroll)
        
        # Charger les concours
        self.load_concours()

        self.parent_frame.after(100, self.force_update_display)
        self.parent_frame.after(200, self.force_update_display)
        self.parent_frame.after(500, self.force_update_display)
        
    def create_info_section(self, parent):
        """Créer la section d'information en haut"""
        info_frame = customtkinter.CTkFrame(
            parent,
            fg_color="white",
            corner_radius=15
        )
        info_frame.pack(fill="x", pady=(0, 20))
        
        info_content = customtkinter.CTkFrame(
            info_frame,
            fg_color="transparent"
        )
        info_content.pack(fill="x", padx=30, pady=25)
        
        # Titre
        title_label = customtkinter.CTkLabel(
            info_content,
            text="🎯 Affectation Automatique des Candidats",
            font=("Arial", 20, "bold"),
            text_color="black"
        )
        title_label.pack(anchor="w")
        
        # Description
        desc_label = customtkinter.CTkLabel(
            info_content,
            text="Système intelligent d'affectation optimisant la répartition des candidats selon les capacités et distances",
            font=("Arial", 14),
            text_color="gray50"
        )
        desc_label.pack(anchor="w", pady=(5, 0))
        
    def create_steps_section(self, parent):
        """Créer la section des étapes d'affectation"""
        steps_frame = customtkinter.CTkFrame(
            parent,
            fg_color="white",
            corner_radius=15
        )
        steps_frame.pack(fill="both", expand=True, pady=(0, 20))
        
        # CORRECTION: Retirer la hauteur fixe et pack_propagate(False)
        steps_content = customtkinter.CTkFrame(
            steps_frame,
            fg_color="transparent"
        )
        steps_content.pack(fill="both", expand=True, padx=30, pady=25)
        # Retirer cette ligne: steps_content.pack_propagate(False)
        
        # Titre de la section
        section_title = customtkinter.CTkLabel(
            steps_content,
            text="📋 Configuration de l'Affectation",
            font=("Arial", 18, "bold"),
            text_color="black"
        )
        section_title.pack(anchor="w", pady=(0, 20))
        
        # Créer toutes les étapes avec un espacement fixe
        self.create_step_1(steps_content)
        self.create_step_2(steps_content)
        self.create_step_3(steps_content)
        self.create_step_4(steps_content)
        self.create_step_5(steps_content)
        self.create_action_button(steps_content)
        
    def create_step_1(self, parent):
        """Étape 1: Sélection du concours"""
        step_frame = customtkinter.CTkFrame(
            parent,
            fg_color="gray95",
            corner_radius=10
        )
        step_frame.pack(fill="x", pady=(0, 15))
    
        content_frame = customtkinter.CTkFrame(
            step_frame,
            fg_color="transparent"
        )
        content_frame.pack(fill="both", expand=True, padx=20, pady=15)
        
        # Header
        header_frame = customtkinter.CTkFrame(
            content_frame,
            fg_color="transparent"
        )
        header_frame.pack(fill="x", pady=(0, 10))
        
        step_number = customtkinter.CTkLabel(
            header_frame,
            text="1️⃣",
            font=("Arial", 16)
        )
        step_number.pack(side="left", padx=(0, 10))
        
        step_title = customtkinter.CTkLabel(
            header_frame,
            text="Sélectionner un concours",
            font=("Arial", 14, "bold"),
            text_color="black"
        )
        step_title.pack(side="left")
        
        # CORRECTION: Configuration améliorée du dropdown
        self.concours_dropdown = customtkinter.CTkComboBox(
            content_frame,
            width=400,
            height=35,
            corner_radius=8,
            fg_color="white",
            border_color="gray80",
            button_color="blue",
            button_hover_color="darkblue",
            dropdown_fg_color="white",
            dropdown_hover_color="gray95",
            font=("Arial", 12),
            dropdown_font=("Arial", 12),
            command=self.on_concours_selected,
            state="readonly"  # CORRECTION: État readonly au lieu de normal
        )
        self.concours_dropdown.pack(fill="x", pady=(5, 0))
        self.concours_dropdown.set("Chargement des concours...")
        
    def create_step_2(self, parent):
        """Étape 2: Information établissement"""
        self.etablissement_frame = customtkinter.CTkFrame(
            parent,
            fg_color="gray95",
            corner_radius=10
        )
        self.etablissement_frame.pack(fill="x", pady=(0, 15))
        
        content_frame = customtkinter.CTkFrame(
            self.etablissement_frame,
            fg_color="transparent"
        )
        content_frame.pack(fill="x", padx=20, pady=15)
        
        # Header
        header_frame = customtkinter.CTkFrame(
            content_frame,
            fg_color="transparent"
        )
        header_frame.pack(fill="x", pady=(0, 10))
        
        step_number = customtkinter.CTkLabel(
            header_frame,
            text="2️⃣",
            font=("Arial", 16)
        )
        step_number.pack(side="left", padx=(0, 10))
        
        step_title = customtkinter.CTkLabel(
            header_frame,
            text="Établissement associé",
            font=("Arial", 14, "bold"),
            text_color="black"
        )
        step_title.pack(side="left")
        
        # Info display
        self.etablissement_info_label = customtkinter.CTkLabel(
            content_frame,
            text="⏳ En attente de sélection d'un concours...",
            font=("Arial", 12),
            text_color="gray50",
            anchor="w"
        )
        self.etablissement_info_label.pack(fill="x", pady=(5, 0))
        
        # Frame pour les détails
        self.details_frame = customtkinter.CTkFrame(
            content_frame,
            fg_color="transparent"
        )
        self.details_frame.pack(fill="x", pady=(10, 0))
        
    def create_step_3(self, parent):
        """Étape 3: Sélection du département"""
        self.departement_frame = customtkinter.CTkFrame(
            parent,
            fg_color="gray95",
            corner_radius=10
        )
        self.departement_frame.pack(fill="x", pady=(0, 15))
        
        content_frame = customtkinter.CTkFrame(
            self.departement_frame,
            fg_color="transparent"
        )
        content_frame.pack(fill="x", padx=20, pady=15)
        
        # Header
        header_frame = customtkinter.CTkFrame(
            content_frame,
            fg_color="transparent"
        )
        header_frame.pack(fill="x", pady=(0, 10))
        
        step_number = customtkinter.CTkLabel(
            header_frame,
            text="3️⃣",
            font=("Arial", 16)
        )
        step_number.pack(side="left", padx=(0, 10))
        
        step_title = customtkinter.CTkLabel(
            header_frame,
            text="Choisir le département principal",
            font=("Arial", 14, "bold"),
            text_color="black"
        )
        step_title.pack(side="left")
        
        # Dropdown
        self.departement_dropdown = customtkinter.CTkComboBox(
            content_frame,
            width=400,
            height=35,
            corner_radius=8,
            fg_color="white",
            border_color="gray80",
            button_color="blue",
            button_hover_color="darkblue",
            dropdown_fg_color="white",
            dropdown_hover_color="gray95",
            font=("Arial", 12),
            dropdown_font=("Arial", 12),
            command=self.on_departement_selected,
            state="disabled"
        )
        self.departement_dropdown.pack(fill="x")
        self.departement_dropdown.set("Sélectionnez d'abord un concours")
        
    def create_step_4(self, parent):
        """Étape 4: Type de concours"""
        self.type_frame = customtkinter.CTkFrame(
            parent,
            fg_color="gray95",
            corner_radius=10
        )
        self.type_frame.pack(fill="x", pady=(0, 15))
        
        content_frame = customtkinter.CTkFrame(
            self.type_frame,
            fg_color="transparent"
        )
        content_frame.pack(fill="x", padx=20, pady=15)
        
        # Header
        header_frame = customtkinter.CTkFrame(
            content_frame,
            fg_color="transparent"
        )
        header_frame.pack(fill="x", pady=(0, 10))
        
        step_number = customtkinter.CTkLabel(
            header_frame,
            text="4️⃣",
            font=("Arial", 16)
        )
        step_number.pack(side="left", padx=(0, 10))
        
        step_title = customtkinter.CTkLabel(
            header_frame,
            text="Type d'épreuve",
            font=("Arial", 14, "bold"),
            text_color="black"
        )
        step_title.pack(side="left")
        
        # Radio buttons
        self.type_var = customtkinter.StringVar(value="")
        
        radio_frame = customtkinter.CTkFrame(
            content_frame,
            fg_color="transparent"
        )
        radio_frame.pack(fill="x")
        
        self.radio_ecrit = customtkinter.CTkRadioButton(
            radio_frame,
            text="Épreuve écrite",
            variable=self.type_var,
            value="ecrit",
            font=("Arial", 12),
            command=self.on_type_selected,
            state="disabled"
        )
        self.radio_ecrit.pack(side="left", padx=(0, 30))
        
        self.radio_oral = customtkinter.CTkRadioButton(
            radio_frame,
            text="Épreuve orale",
            variable=self.type_var,
            value="oral",
            font=("Arial", 12),
            command=self.on_type_selected,
            state="disabled"
        )
        self.radio_oral.pack(side="left")
        
        # Horaire info
        self.horaire_info_label = customtkinter.CTkLabel(
            content_frame,
            text="⏳ Sélectionnez un concours pour voir les options disponibles",
            font=("Arial", 11),
            text_color="gray50"
        )
        self.horaire_info_label.pack(fill="x", pady=(10, 0))
        
    def create_step_5(self, parent):
        """Étape 5: Salles disponibles"""
        self.salles_frame = customtkinter.CTkFrame(
            parent,
            fg_color="gray95",
            corner_radius=10
        )
        self.salles_frame.pack(fill="x", pady=(0, 15))
        
        content_frame = customtkinter.CTkFrame(
            self.salles_frame,
            fg_color="transparent"
        )
        content_frame.pack(fill="both", expand=True, padx=20, pady=15)
        
        # Header
        header_frame = customtkinter.CTkFrame(
            content_frame,
            fg_color="transparent"
        )
        header_frame.pack(fill="x", pady=(0, 10))
        
        step_number = customtkinter.CTkLabel(
            header_frame,
            text="5️⃣",
            font=("Arial", 16)
        )
        step_number.pack(side="left", padx=(0, 10))
        
        step_title = customtkinter.CTkLabel(
            header_frame,
            text="Salles disponibles",
            font=("Arial", 14, "bold"),
            text_color="black"
        )
        step_title.pack(side="left")
        
        # Message d'attente
        self.salles_waiting_label = customtkinter.CTkLabel(
            content_frame,
            text="⏳ Sélectionnez un département et un type d'épreuve pour voir les salles",
            font=("Arial", 12),
            text_color="gray50"
        )
        self.salles_waiting_label.pack(pady=20)
        
        # Salles list (scrollable) - initialement caché
        self.salles_scroll = customtkinter.CTkScrollableFrame(
            content_frame,
            height=150,
            fg_color="white",
            corner_radius=8
        )
        
    def create_action_button(self, parent):
        """Créer le bouton d'action principal"""
        spacer_frame = customtkinter.CTkFrame(
            parent,
            fg_color="transparent",
            height=20
        )
        spacer_frame.pack(fill="x")

        self.action_frame = customtkinter.CTkFrame(
            parent,
            fg_color="transparent"
        )
        self.action_frame.pack(fill="x", pady=(20, 0))

        self.launch_button = customtkinter.CTkButton(
            self.action_frame,
            text="🚀 Lancer l'affectation",
            font=("Arial", 14, "bold"),
            height=45,
            width=250,  
            corner_radius=10,
            fg_color="gray",
            hover_color="gray",
            command=self.launch_affectation,
            state="disabled"
        )
        self.launch_button.pack(pady=10)
        
        # Info label
        self.button_info_label = customtkinter.CTkLabel(
            self.action_frame,
            text="⏳ Complétez toutes les étapes pour activer le bouton",
            font=("Arial", 11),
            text_color="gray50"
        )
        self.button_info_label.pack(pady=(5, 0))
        
    def create_results_section(self, parent):
        """Créer la section des résultats"""
        self.results_frame = customtkinter.CTkFrame(
            parent,
            fg_color="white",
            corner_radius=15
        )
        # Ne pas pack maintenant - sera affiché après l'affectation
        
        results_content = customtkinter.CTkFrame(
            self.results_frame,
            fg_color="transparent"
        )
        results_content.pack(fill="both", expand=True, padx=30, pady=25)
        
        # Header avec options d'export
        header_frame = customtkinter.CTkFrame(
            results_content,
            fg_color="transparent"
        )
        header_frame.pack(fill="x", pady=(0, 15))
        
        results_title = customtkinter.CTkLabel(
            header_frame,
            text="📊 Résultats de l'affectation",
            font=("Arial", 18, "bold"),
            text_color="black"
        )
        results_title.pack(side="left")
        
        # Boutons d'export
        export_frame = customtkinter.CTkFrame(
            header_frame,
            fg_color="transparent"
        )
        export_frame.pack(side="right")
        
        self.export_pdf_button = customtkinter.CTkButton(
            export_frame,
            text="📄 PDF",
            width=80,
            height=32,
            corner_radius=8,
            fg_color="red",
            hover_color="darkred",
            command=self.export_pdf,
            state="disabled"
        )
        self.export_pdf_button.pack(side="left", padx=(0, 10))
        
        self.export_excel_button = customtkinter.CTkButton(
            export_frame,
            text="📊 Excel",
            width=80,
            height=32,
            corner_radius=8,
            fg_color="green",
            hover_color="darkgreen",
            command=self.export_excel,
            state="disabled"
        )
        self.export_excel_button.pack(side="left")
        
        # Zone de messages
        self.message_text = customtkinter.CTkTextbox(
            results_content,
            height=300,
            fg_color="gray95",
            corner_radius=8,
            font=("Arial", 12)
        )
        self.message_text.pack(fill="both", expand=True)

    def load_concours(self):
        """Charger la liste des concours depuis la base de données"""
        def load():
            try:
                conn = connect_db()
                cursor = conn.cursor(dictionary=True)
                
                cursor.execute("""
                    SELECT c.id_concours, c.titre, c.type_concours, c.nb_candidats,
                        c.id_etablissement, c.date_ecrit, c.date_oral,
                        c.heure_ecrit, c.heure_oral,
                        e.nom_etablissement
                    FROM concours c
                    LEFT JOIN etablissements e ON c.id_etablissement = e.id_etablissement
                    ORDER BY c.created_at DESC
                """)
                
                concours_list = cursor.fetchall()
                conn.close()
                
                self.parent_frame.after(0, self.update_concours_dropdown, concours_list)
                
            except Exception as e:
                print(f"Erreur chargement concours: {e}")
                self.parent_frame.after(0, lambda: self.concours_dropdown.set("Erreur de chargement"))
        
        threading.Thread(target=load, daemon=True).start()

    def update_concours_dropdown(self, concours_list):
        """Mettre à jour le dropdown des concours"""
        if not concours_list:
            self.concours_dropdown.set("Aucun concours disponible")
            self.concours_dropdown.configure(values=[])
            return
            
        self.concours_data = {}
        values = []
        
        for c in concours_list:
            type_concours = c.get('type_concours', 'N/A')
            nb_candidats = c.get('nb_candidats', 0)
            display_key = f"{c['titre']} - {type_concours} ({nb_candidats} candidats)"
            
            self.concours_data[display_key] = c
            values.append(display_key)
        
        self.concours_dropdown.configure(values=values)
        self.concours_dropdown.set("Sélectionnez un concours...")
        
    def on_concours_selected(self, choice):
        """Gérer la sélection d'un concours"""
        if choice in self.concours_data:
            self.selected_concours = self.concours_data[choice]
            
            # Réinitialiser les sélections
            self.selected_departement = None
            self.selected_type = None
            self.type_var.set("")
            
            # Afficher l'établissement
            self.show_etablissement_info()
            
            # Charger les départements
            self.load_departements()
            
            # Mettre à jour les options de type
            self.update_type_options()
            
            # Réinitialiser les salles
            self.reset_salles_display()
            
    def show_etablissement_info(self):
        """Afficher les informations de l'établissement"""
        if self.selected_concours:
            etablissement_nom = self.selected_concours.get('nom_etablissement', 'Non défini')
            etablissement_id = self.selected_concours.get('id_etablissement', 'N/A')
            
            # Mettre à jour le texte avec les infos
            self.etablissement_info_label.configure(
                text=f"🏛️ {etablissement_nom} (ID: {etablissement_id})",
                font=("Arial", 12, "bold"),
                text_color="blue"
            )
            
            # Nettoyer et afficher les détails
            for widget in self.details_frame.winfo_children():
                widget.destroy()
            
            details_text = []
            
            if self.selected_concours.get('type_concours'):
                details_text.append(f"📝 Type: {self.selected_concours['type_concours']}")
            
            if self.selected_concours.get('nb_candidats'):
                details_text.append(f"👥 Candidats prévus: {self.selected_concours['nb_candidats']}")
            
            if self.selected_concours.get('date_ecrit'):
                date_ecrit = self.selected_concours['date_ecrit'].strftime('%d/%m/%Y')
                details_text.append(f"📅 Date écrit: {date_ecrit}")
                
            if self.selected_concours.get('date_oral'):
                date_oral = self.selected_concours['date_oral'].strftime('%d/%m/%Y')
                details_text.append(f"📅 Date oral: {date_oral}")
            
            for detail in details_text:
                detail_label = customtkinter.CTkLabel(
                    self.details_frame,
                    text=detail,
                    font=("Arial", 11),
                    text_color="gray60",
                    anchor="w"
                )
                detail_label.pack(fill="x", pady=1)
                
    def load_departements(self):
        """Charger les départements de l'établissement"""
        if not self.selected_concours:
            return
            
        # Afficher message de chargement
        self.departement_dropdown.set("Chargement des départements...")
        self.departement_dropdown.configure(state="disabled")
            
        def load():
            try:
                conn = connect_db()
                cursor = conn.cursor(dictionary=True)
                
                if not self.selected_concours.get('id_etablissement'):
                    print("Erreur: id_etablissement manquant")
                    self.parent_frame.after(0, self.update_departement_dropdown, [])
                    return
                
                cursor.execute("""
                    SELECT id_dep, nom
                    FROM departement
                    WHERE id_etablissement = %s
                    ORDER BY nom
                """, (self.selected_concours['id_etablissement'],))
                
                departements = cursor.fetchall()
                conn.close()
                
                self.parent_frame.after(0, self.update_departement_dropdown, departements)
                
            except Exception as e:
                print(f"Erreur chargement départements: {e}")
                self.parent_frame.after(0, self.update_departement_dropdown, [])
                
        threading.Thread(target=load, daemon=True).start()
        
    def update_departement_dropdown(self, departements):
        """Mettre à jour le dropdown des départements"""
        self.departements = departements
        
        if not departements:
            self.departement_dropdown.set("Aucun département disponible")
            self.departement_dropdown.configure(values=[], state="disabled")
            return
            
        values = [f"{d['nom']}" for d in departements]
        self.departement_dropdown.configure(values=values, state="normal")
        self.departement_dropdown.set("Sélectionnez un département...")
        
    def update_type_options(self):
        """Mettre à jour les options de type selon le concours"""
        if not self.selected_concours:
            return
            
        # Réinitialiser
        self.type_var.set("")
        self.radio_ecrit.configure(state="disabled")
        self.radio_oral.configure(state="disabled")
        self.horaire_info_label.configure(text="")
        
        # Vérifier les options disponibles
        has_ecrit = self.selected_concours.get('date_ecrit') and self.selected_concours.get('heure_ecrit')
        has_oral = self.selected_concours.get('date_oral') and self.selected_concours.get('heure_oral')
        
        if has_ecrit:
            self.radio_ecrit.configure(state="normal")
            
        if has_oral:
            self.radio_oral.configure(state="normal")
            
        # Mettre à jour le message
        if not has_ecrit and not has_oral:
            self.horaire_info_label.configure(
                text="⚠️ Aucune date/heure définie pour ce concours",
                text_color="orange"
            )
        else:
            self.horaire_info_label.configure(
                text="Sélectionnez le type d'épreuve",
                text_color="gray50"
            )
            
    def on_departement_selected(self, choice):
        """Gérer la sélection d'un département"""
        self.selected_departement = next(
            (d for d in self.departements if d['nom'] == choice), 
            None
        )
        
        # Charger les salles si un type est sélectionné
        if self.selected_type:
            self.load_salles()
        else:
            self.update_button_state()
                
    def on_type_selected(self):
        """Gérer la sélection du type d'épreuve"""
        self.selected_type = self.type_var.get()
        
        # Afficher l'horaire
        if self.selected_type == "ecrit":
            heure = self.selected_concours.get('heure_ecrit')
            date = self.selected_concours.get('date_ecrit')
        else:
            heure = self.selected_concours.get('heure_oral')
            date = self.selected_concours.get('date_oral')
            
        if heure and date:
            # Formater l'heure
            if hasattr(heure, 'total_seconds'):
                total_seconds = int(heure.total_seconds())
                hours = total_seconds // 3600
                minutes = (total_seconds % 3600) // 60
                heure_str = f"{hours:02d}:{minutes:02d}"
            else:
                heure_str = str(heure)
                
            self.horaire_info_label.configure(
                text=f"📅 {date.strftime('%d/%m/%Y')} à {heure_str}",
                text_color="blue"
            )
            
        # Charger les salles si département sélectionné
        if self.selected_departement:
            self.load_salles()
        else:
            self.update_button_state()
            
    def reset_salles_display(self):
        """Réinitialiser l'affichage des salles"""
        # Cacher le scroll et afficher le message d'attente
        self.salles_scroll.pack_forget()
        self.salles_waiting_label.pack(pady=20)
        self.salles_waiting_label.configure(
            text="⏳ Sélectionnez un département et un type d'épreuve pour voir les salles"
        )
        
        # Désactiver le bouton
        self.launch_button.configure(
            state="disabled",
            fg_color="gray",
            hover_color="gray",
            text="🚀 Lancer l'affectation"
        )
        self.button_info_label.configure(
            text="⏳ Complétez toutes les étapes pour activer le bouton"
        )
        
    def load_salles(self):
        """Charger les salles disponibles"""
        if not all([self.selected_concours, self.selected_departement, self.selected_type]):
            return
            
        # Afficher message de chargement
        self.salles_waiting_label.configure(
            text="⏳ Chargement des salles en cours..."
        )
            
        def load():
            try:
                conn = connect_db()
                cursor = conn.cursor(dictionary=True)
                
                # Récupérer l'heure selon le type
                if self.selected_type == "ecrit":
                    heure_concours = self.selected_concours.get('heure_ecrit')
                    date_concours = self.selected_concours.get('date_ecrit')
                    champ_heure = 'heure_ecrit'
                else:
                    heure_concours = self.selected_concours.get('heure_oral')
                    date_concours = self.selected_concours.get('date_oral')
                    champ_heure = 'heure_oral'
                
                # Récupérer toutes les salles du département
                cursor.execute("""
                    SELECT s.id_salle, s.nom_salle, s.capacite, s.etage
                    FROM salle s
                    WHERE s.id_dep = %s
                    ORDER BY s.nom_salle
                """, (self.selected_departement['id_dep'],))
                
                salles = cursor.fetchall()
                
                # Vérifier la disponibilité
                salles_avec_dispo = []
                for salle in salles:
                    cursor.execute(f"""
                        SELECT COUNT(*) as nb_occupations
                        FROM affectation_salle
                        WHERE id_salle = %s 
                        AND date_concours = %s
                        AND {champ_heure} = %s
                    """, (salle['id_salle'], date_concours, heure_concours))
                    
                    occupation = cursor.fetchone()
                    salle['disponible'] = occupation['nb_occupations'] == 0
                    salles_avec_dispo.append(salle)
                
                conn.close()
                
                self.parent_frame.after(0, self.display_salles, salles_avec_dispo)
                
            except Exception as e:
                print(f"Erreur chargement salles: {e}")
                self.parent_frame.after(0, self.display_salles_error)
                
        threading.Thread(target=load, daemon=True).start()
        
    def display_salles(self, salles):
        """Afficher les salles dans l'interface"""
        # Cacher le message d'attente et afficher le scroll
        self.salles_waiting_label.pack_forget()
        self.salles_scroll.pack(fill="both", expand=True, pady=(10, 0))
        
        # Nettoyer
        for widget in self.salles_scroll.winfo_children():
            widget.destroy()
            
        if not salles:
            no_salle_label = customtkinter.CTkLabel(
                self.salles_scroll,
                text="Aucune salle trouvée dans ce département",
                font=("Arial", 12),
                text_color="gray50"
            )
            no_salle_label.pack(pady=20)
            self.update_button_state()
            return
            
        # Afficher les salles
        self.salles_disponibles = []
        for salle in salles:
            salle_frame = customtkinter.CTkFrame(
                self.salles_scroll,
                fg_color="gray95" if salle['disponible'] else "lightcoral",
                corner_radius=8
            )
            salle_frame.pack(fill="x", pady=2, padx=5)
            
            info_frame = customtkinter.CTkFrame(
                salle_frame,
                fg_color="transparent"
            )
            info_frame.pack(fill="x", padx=15, pady=10)
            
            # Nom et capacité
            name_label = customtkinter.CTkLabel(
                info_frame,
                text=f"📍 {salle['nom_salle']} - Capacité: {salle['capacite']} places",
                font=("Arial", 12, "bold"),
                text_color="black" if salle['disponible'] else "white",
                anchor="w"
            )
            name_label.pack(side="left", fill="x", expand=True)
            
            # Status
            if salle['disponible']:
                status_text = "✅ Disponible"
                status_color = "green"
                self.salles_disponibles.append(salle)
            else:
                status_text = "❌ Occupée"
                status_color = "red"
                
            status_label = customtkinter.CTkLabel(
                info_frame,
                text=status_text,
                font=("Arial", 11),
                text_color=status_color
            )
            status_label.pack(side="right")
            
            # Étage
            if salle.get('etage'):
                etage_label = customtkinter.CTkLabel(
                    info_frame,
                    text=f"🏢 {salle['etage']}",
                    font=("Arial", 10),
                    text_color="gray50",
                    anchor="w"
                )
                etage_label.pack(side="left", padx=(20, 0))
        
        self.parent_frame.after(100, self.force_update_display)        
        # Mettre à jour l'état du bouton
        self.update_button_state()
            
    def display_salles_error(self):
        """Afficher une erreur lors du chargement des salles"""
        self.salles_waiting_label.pack_forget()
        self.salles_scroll.pack(fill="both", expand=True, pady=(10, 0))
        
        for widget in self.salles_scroll.winfo_children():
            widget.destroy()
            
        error_label = customtkinter.CTkLabel(
            self.salles_scroll,
            text="❌ Erreur lors du chargement des salles",
            font=("Arial", 12),
            text_color="red"
        )
        error_label.pack(pady=20)
        self.update_button_state()
        
    def update_button_state(self):
        """Mettre à jour l'état du bouton selon les conditions"""
        if self.salles_disponibles:
            self.launch_button.configure(
                state="normal",
                fg_color="green",
                hover_color="darkgreen"
            )
            self.button_info_label.configure(
                text=f"✅ {len(self.salles_disponibles)} salles disponibles - Prêt pour l'affectation",
                text_color="green"
            )
        else:
            self.launch_button.configure(
                state="disabled",
                fg_color="gray",
                hover_color="gray"
            )
            if self.selected_concours and self.selected_departement and self.selected_type:
                self.button_info_label.configure(
                    text="⚠️ Aucune salle disponible pour l'affectation",
                    text_color="orange"
                )
        
    def launch_affectation(self):
        """Lancer le processus d'affectation"""
        # Confirmation
        result = messagebox.askyesno(
            "Confirmation",
            f"Voulez-vous lancer l'affectation pour le concours '{self.selected_concours['titre']}' ?\n\n"
            f"Département: {self.selected_departement['nom']}\n"
            f"Type: {self.selected_type.capitalize()}\n"
            f"Salles disponibles: {len(self.salles_disponibles)}"
        )
        
        if not result:
            return
            
        # Désactiver le bouton
        self.launch_button.configure(state="disabled", text="⏳ Affectation en cours...")
        
        # Afficher la zone de résultats
        self.results_frame.pack(fill="both", expand=True, pady=(20, 0))
        self.message_text.delete("1.0", "end")
        self.message_text.insert("1.0", "🚀 Démarrage de l'affectation...\n\n")
        
        # Lancer en arrière-plan
        threading.Thread(target=self.process_affectation, daemon=True).start()
        
    def process_affectation(self):
        """Processus d'affectation des candidats"""
        try:
            conn = connect_db()
            cursor = conn.cursor(dictionary=True)
            
            # Log initial
            self.log_message("📊 Récupération des candidats inscrits...")
            
            # Récupérer les candidats (version simplifiée)
            cursor.execute("""
                SELECT c.id_candi, c.username, c.email, cc.date_inscription
                FROM candidat c
                JOIN concours_candidat cc ON c.id_candi = cc.id_candi
                WHERE cc.id_concours = %s
                ORDER BY cc.date_inscription ASC
            """, (self.selected_concours['id_concours'],))
            
            candidats = cursor.fetchall()
            self.log_message(f"✅ {len(candidats)} candidats trouvés pour le concours '{self.selected_concours['titre']}'\n")
         
            
            if not candidats:
                self.log_message("⚠️ Aucun candidat trouvé!")
                self.parent_frame.after(0, self.affectation_complete, False)
                return
                
            # Récupérer les distances entre salles
            self.log_message("📏 Chargement des distances entre salles...")
            
            if self.salles_disponibles:
                salle_ids = [str(s['id_salle']) for s in self.salles_disponibles]
                try:
                    cursor.execute(f"""
                        SELECT id_salle1, id_salle2, distance
                        FROM distance_salles
                        WHERE id_salle1 IN ({','.join(salle_ids)}) 
                        OR id_salle2 IN ({','.join(salle_ids)})
                    """)
                    distances_salles = cursor.fetchall()
                except Exception as e:
                    self.log_message(f"⚠️ Table distance_salles non disponible: {e}")
                    distances_salles = []
            else:
                distances_salles = []
            
            # Récupérer les distances entre départements SANS id_etablissement
            self.log_message("📏 Chargement des distances entre départements...")
            
            try:
                cursor.execute("""
                    SELECT id_dep1, id_dep2, distance
                    FROM distance_departements
                """)
                distances_deps = cursor.fetchall()
            except Exception as e:
                self.log_message(f"⚠️ Table distance_departements non disponible: {e}")
                distances_deps = []
            
            # Trier les salles par proximité
            salles_triees = self.trier_salles_par_distance(
                self.salles_disponibles.copy(), 
                distances_salles
            )
            
            # Préparer les données d'affectation
            if self.selected_type == "ecrit":
                date_concours = self.selected_concours['date_ecrit']
                heure_concours = self.selected_concours['heure_ecrit']
            else:
                date_concours = self.selected_concours['date_oral']
                heure_concours = self.selected_concours['heure_oral']
                
            # Affecter les candidats
            self.log_message("\n🎯 Début de l'affectation des candidats...\n")
            
            candidats_affectes = 0
            affectations = []
            
            for candidat in candidats:
                affecte = False
                
                # Essayer d'affecter dans les salles du département sélectionné
                for salle in salles_triees:
                    if salle['places_restantes'] > 0:
                        # Créer l'affectation
                        affectation_data = {
                            'id_candi': candidat['id_candi'],
                            'id_salle': salle['id_salle'],
                            'id_concours': self.selected_concours['id_concours'],
                            'date_concours': date_concours,
                            'heure_ecrit': heure_concours if self.selected_type == "ecrit" else None,
                            'heure_oral': heure_concours if self.selected_type == "oral" else None
                        }
                        
                        affectations.append(affectation_data)
                        salle['places_restantes'] -= 1
                        candidats_affectes += 1
                        
                        self.log_message(
                            f"✅ {candidat['username']} → {salle['nom_salle']} "
                            f"(Places restantes: {salle['places_restantes']})"
                        )
                        
                        affecte = True
                        break
                        
                if not affecte:
                    # Si toutes les salles sont pleines, chercher dans d'autres départements
                    self.log_message(
                        f"\n⚠️ Plus de places dans le département principal pour {candidat['username']}"
                    )
                    
                    # Trouver un autre département
                    autre_salle = self.trouver_salle_autre_departement(
                        cursor, candidat, date_concours, heure_concours, distances_deps
                    )
                    
                    if autre_salle:
                        affectation_data = {
                            'id_candi': candidat['id_candi'],
                            'id_salle': autre_salle['id_salle'],
                            'id_concours': self.selected_concours['id_concours'],
                            'date_concours': date_concours,
                            'heure_ecrit': heure_concours if self.selected_type == "ecrit" else None,
                            'heure_oral': heure_concours if self.selected_type == "oral" else None
                        }
                        
                        affectations.append(affectation_data)
                        candidats_affectes += 1
                        
                        self.log_message(
                            f"✅ {candidat['username']} → {autre_salle['nom_salle']} "
                            f"(Département: {autre_salle['nom']})"
                        )
                    else:
                        self.log_message(
                            f"❌ Impossible d'affecter {candidat['username']} - "
                            f"Aucune salle disponible!"
                        )
                        
            # Enregistrer les affectations
            if affectations:
                self.log_message(f"\n💾 Enregistrement de {len(affectations)} affectations...")
                
                for aff in affectations:
                    cursor.execute("""
                        INSERT INTO affectation_salle 
                        (id_candi, id_salle, id_concours, date_concours, heure_ecrit, heure_oral)
                        VALUES (%(id_candi)s, %(id_salle)s, %(id_concours)s, 
                                %(date_concours)s, %(heure_ecrit)s, %(heure_oral)s)
                    """, aff)
                    
                conn.commit()
                self.log_message("✅ Affectations enregistrées avec succès!\n")
                
            # Résumé final
            self.log_message("\n" + "="*50)
            self.log_message("📊 RÉSUMÉ DE L'AFFECTATION")
            self.log_message("="*50)
            self.log_message(f"Total candidats: {len(candidats)}")
            self.log_message(f"Candidats affectés: {candidats_affectes}")
            self.log_message(f"Candidats non affectés: {len(candidats) - candidats_affectes}")
            if len(candidats) > 0:
                self.log_message(f"Taux de réussite: {(candidats_affectes/len(candidats)*100):.1f}%")
            
            # Stocker les résultats
            self.affectation_results = {
                'affectations': affectations,
                'candidats': candidats,
                'concours': self.selected_concours,
                'departement': self.selected_departement,
                'type': self.selected_type,
                'date': date_concours,
                'heure': heure_concours
            }
            
            conn.close()
            
            # Terminer
            self.parent_frame.after(0, self.affectation_complete, True)
            
        except Exception as e:
            print(f"Erreur affectation: {e}")
            self.log_message(f"\n❌ ERREUR: {str(e)}")
            self.parent_frame.after(0, self.affectation_complete, False)

    def verifier_inscriptions_concours(self):
        """Vérifier combien de candidats sont inscrits au concours sélectionné"""
        if not self.selected_concours:
            return
            
        try:
            conn = connect_db()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute("""
                SELECT COUNT(*) as nb_inscrits
                FROM concours_candidat
                WHERE id_concours = %s
            """, (self.selected_concours['id_concours'],))
            
            result = cursor.fetchone()
            conn.close()
            
            return result['nb_inscrits'] if result else 0
            
        except Exception as e:
            print(f"Erreur vérification inscriptions: {e}")
            return 0        
    def trier_salles_par_distance(self, salles, distances):
        """Trier les salles par distance croissante"""
        # Ajouter les places restantes
        for salle in salles:
            salle['places_restantes'] = salle['capacite']
            
        # Si pas de distances, retourner l'ordre par défaut
        if not distances:
            return salles
            
        # Créer un graphe de distances
        graph = {}
        for d in distances:
            if d['id_salle1'] not in graph:
                graph[d['id_salle1']] = {}
            if d['id_salle2'] not in graph:
                graph[d['id_salle2']] = {}
                
            graph[d['id_salle1']][d['id_salle2']] = d['distance']
            graph[d['id_salle2']][d['id_salle1']] = d['distance']
            
        # Trier par distance moyenne
        def distance_moyenne(salle):
            if salle['id_salle'] not in graph:
                return float('inf')
                
            distances = []
            for autre_salle in salles:
                if autre_salle['id_salle'] != salle['id_salle']:
                    if autre_salle['id_salle'] in graph[salle['id_salle']]:
                        distances.append(graph[salle['id_salle']][autre_salle['id_salle']])
                        
            return sum(distances) / len(distances) if distances else float('inf')
            
        return sorted(salles, key=distance_moyenne)
        
    def trouver_salle_autre_departement(self, cursor, candidat, date_concours, heure_concours, distances_deps):
        """Trouver une salle dans un autre département - version simplifiée"""
        try:
            # Déterminer le champ horaire
            if self.selected_type == "ecrit":
                champ_heure = "heure_ecrit"
            else:
                champ_heure = "heure_oral"
                
            # CORRECTION : Récupérer les autres départements SANS filtre id_etablissement
            cursor.execute("""
                SELECT d.id_dep, d.nom
                FROM departement d
                WHERE d.id_dep != %s
                ORDER BY d.nom
            """, (self.selected_departement['id_dep'],))
            
            autres_deps = cursor.fetchall()
            
            # Si on a des distances, trier par distance, sinon utiliser l'ordre alphabétique
            if distances_deps and autres_deps:
                deps_tries = self.trier_departements_par_distance(
                    autres_deps, 
                    self.selected_departement['id_dep'], 
                    distances_deps
                )
            else:
                deps_tries = autres_deps
            
            # Chercher une salle disponible
            for dep in deps_tries:
                cursor.execute(f"""
                    SELECT s.id_salle, s.nom_salle, s.capacite, d.nom
                    FROM salle s
                    JOIN departement d ON s.id_dep = d.id_dep
                    WHERE s.id_dep = %s
                    AND s.capacite > (
                        SELECT COUNT(*) FROM affectation_salle
                        WHERE id_salle = s.id_salle 
                        AND date_concours = %s AND {champ_heure} = %s
                    )
                    ORDER BY s.capacite DESC
                    LIMIT 1
                """, (dep['id_dep'], date_concours, heure_concours))
                
                salle = cursor.fetchone()
                if salle:
                    return salle
                    
            return None
            
        except Exception as e:
            print(f"Erreur recherche autre département: {e}")
            return None
    def trier_departements_par_distance(self, departements, dep_origine, distances):
        """Trier les départements par distance croissante"""
        if not distances:
            return departements
            
        # Créer un dictionnaire de distances
        dist_dict = {}
        for d in distances:
            key1 = (d['id_dep1'], d['id_dep2'])
            key2 = (d['id_dep2'], d['id_dep1'])
            dist_dict[key1] = d['distance']
            dist_dict[key2] = d['distance']
            
        # Fonction de tri
        def get_distance(dep):
            key = (dep_origine, dep['id_dep'])
            return dist_dict.get(key, float('inf'))
            
        return sorted(departements, key=get_distance)
        
    def log_message(self, message):
        """Ajouter un message au log"""
        self.parent_frame.after(0, lambda: self.message_text.insert("end", f"{message}\n"))
        self.parent_frame.after(0, lambda: self.message_text.see("end"))
        
    def affectation_complete(self, success):
        """Finaliser l'affectation"""
        if success:
            self.launch_button.configure(
                state="normal", 
                text="✅ Affectation terminée",
                fg_color="green"
            )
            
            # Activer les boutons d'export
            self.export_pdf_button.configure(state="normal")
            self.export_excel_button.configure(state="normal")
            
            messagebox.showinfo(
                "Succès",
                "L'affectation a été réalisée avec succès!"
            )
        else:
            self.launch_button.configure(
                state="normal", 
                text="❌ Affectation échouée",
                fg_color="red"
            )
            
    def export_pdf(self):
        """Exporter les résultats en PDF"""
        if not hasattr(self, 'affectation_results'):
            messagebox.showwarning("Attention", "Aucun résultat à exporter")
            return
            
        try:
            from pathlib import Path
            try:
                export_dir = self.get_export_directory()
                if export_dir is None:
                    export_dir = Path.cwd()
            except:
                export_dir = Path.cwd()
            
            # Créer le nom de fichier
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = export_dir / f"affectation_{self.selected_concours['id_concours']}_{timestamp}.pdf"
            
            # S'assurer que filename est une string pour SimpleDocTemplate
            filename_str = str(filename)
            
            # Créer le document
            doc = SimpleDocTemplate(filename_str, pagesize=A4)
            elements = []
            styles = getSampleStyleSheet()
            
            # Titre
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=20,
                textColor=colors.HexColor('#1f77b4'),
                spaceAfter=20,
                alignment=1
            )
            
            # En-tête avec établissement
            header_info = f"""
            <b>Établissement:</b> {self.selected_concours.get('nom_etablissement', 'Non défini')}<br/>
            <b>Concours:</b> {self.selected_concours['titre']}<br/>
            <b>Type:</b> {self.selected_type.capitalize()}<br/>
            <b>Date:</b> {self.affectation_results['date'].strftime('%d/%m/%Y')}<br/>
            """
            
            # Formater l'heure
            heure = self.affectation_results['heure']
            if hasattr(heure, 'total_seconds'):
                total_seconds = int(heure.total_seconds())
                hours = total_seconds // 3600
                minutes = (total_seconds % 3600) // 60
                heure_str = f"{hours:02d}:{minutes:02d}"
            else:
                heure_str = str(heure)
                
            header_info += f"<b>Heure:</b> {heure_str}<br/>"
            header_info += f"<b>Département principal:</b> {self.selected_departement['nom']}"
            
            elements.append(Paragraph("Résultats d'Affectation", title_style))
            elements.append(Paragraph(header_info, styles['Normal']))
            elements.append(Spacer(1, 0.3*inch))
            
            # Tableau avec ID candidat et CIN
            data = [['ID Candidat', 'Nom', 'CIN', 'Salle', 'Département']]
            
            # Récupérer les données avec CIN
            conn = connect_db()
            cursor = conn.cursor(dictionary=True)
            
            for aff in self.affectation_results['affectations']:
                # Récupérer le candidat avec CIN
                cursor.execute("""
                    SELECT c.id_candi, c.username, c.cin
                    FROM candidat c
                    WHERE c.id_candi = %s
                """, (aff['id_candi'],))
                
                candidat = cursor.fetchone()
                
                cursor.execute("""
                    SELECT s.nom_salle, d.nom
                    FROM salle s
                    JOIN departement d ON s.id_dep = d.id_dep
                    WHERE s.id_salle = %s
                """, (aff['id_salle'],))
                
                salle_info = cursor.fetchone()
                
                data.append([
                    str(candidat['id_candi']) if candidat else 'Inconnu',
                    candidat['username'] if candidat else 'Inconnu',
                    candidat['cin'] if candidat and candidat.get('cin') else 'Non défini',
                    salle_info['nom_salle'] if salle_info else 'Inconnue',
                    salle_info['nom'] if salle_info else 'Inconnu'
                ])
                
            conn.close()
            
            # Créer le tableau
            table = Table(data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(table)
            
            # Générer le PDF
            doc.build(elements)
            
            messagebox.showinfo(
                "Export PDF",
                f"Le fichier PDF a été créé avec succès dans:\n{filename_str}"
            )
            
            # Ouvrir le fichier
            os.startfile(filename_str)
            
        except Exception as e:
            print(f"Erreur export PDF: {e}")
            messagebox.showerror(
                "Erreur",
                f"Impossible de créer le PDF:\n{str(e)}"
            )

            
    def export_excel(self):
        """Exporter les résultats en Excel"""
        if not hasattr(self, 'affectation_results'):
            messagebox.showwarning("Attention", "Aucun résultat à exporter")
            return
            
        try:
            export_dir = self.get_export_directory()

            # Préparer les données
            conn = connect_db()
            cursor = conn.cursor(dictionary=True)

            export_data = []
            for aff in self.affectation_results['affectations']:
                cursor.execute("""
                    SELECT c.id_candi, c.username, c.cin, c.email
                    FROM candidat c
                    WHERE c.id_candi = %s
                """, (aff['id_candi'],))
                
                candidat = cursor.fetchone()
                
                cursor.execute("""
                    SELECT s.nom_salle, d.nom
                    FROM salle s
                    JOIN departement d ON s.id_dep = d.id_dep
                    WHERE s.id_salle = %s
                """, (aff['id_salle'],))
                
                salle_info = cursor.fetchone()
                
                # Formater l'heure
                heure = self.affectation_results['heure']
                if hasattr(heure, 'total_seconds'):
                    total_seconds = int(heure.total_seconds())
                    hours = total_seconds // 3600
                    minutes = (total_seconds % 3600) // 60
                    heure_str = f"{hours:02d}:{minutes:02d}"
                else:
                    heure_str = str(heure)
                
                export_data.append({
                    'ID Candidat': candidat['id_candi'] if candidat else '',
                    'Nom Candidat': candidat.get('username', 'Inconnu') if candidat else 'Inconnu',
                    'CIN': candidat.get('cin', 'Non défini') if candidat and candidat.get('cin') else 'Non défini',
                    'Salle': salle_info['nom_salle'] if salle_info else 'Inconnue',
                    'Département': salle_info['nom'] if salle_info else 'Inconnu'
                })
                
                
            conn.close()
            
            # Créer le DataFrame
            df = pd.DataFrame(export_data)
            
            # Nom du fichier
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"affectation_{self.selected_concours['id_concours']}_{timestamp}.xlsx"
            
            # Créer le fichier Excel
            with pd.ExcelWriter(filename, engine='xlsxwriter') as writer:
                info_df = pd.DataFrame({
                    'Informations': [
                        'Établissement',
                        'Concours', 
                        'Type',
                        'Date',
                        'Heure',
                        'Département principal'
                    ],
                    'Valeurs': [
                        self.selected_concours.get('nom_etablissement', 'Non défini'),
                        self.selected_concours['titre'],
                        self.selected_type.capitalize(),
                        self.affectation_results['date'].strftime('%d/%m/%Y'),
                        heure_str,
                        self.selected_departement['nom']
                    ]
                })
                
                info_df.to_excel(writer, sheet_name='Informations', index=False)
                df.to_excel(writer, sheet_name='Affectations', index=False)
                
                # Formatage
                workbook = writer.book
                worksheet = writer.sheets['Affectations']
                
                header_format = workbook.add_format({
                    'bold': True,
                    'text_wrap': True,
                    'valign': 'top',
                    'fg_color': '#D7E4BD',
                    'border': 1
                })
                
                for col_num, value in enumerate(df.columns.values):
                    worksheet.write(0, col_num, value, header_format)
                    
                # Ajuster la largeur des colonnes
                for i, col in enumerate(df.columns):
                    column_width = max(df[col].astype(str).str.len().max(), len(col)) + 2
                    worksheet.set_column(i, i, column_width)
                    
            messagebox.showinfo(
                "Export Excel",
                f"Le fichier Excel a été créé avec succès dans:\n{filename}"
            )
            # Ouvrir le fichier
            os.startfile(str(filename))
            
        except Exception as e:
            print(f"Erreur export Excel: {e}")
            messagebox.showerror(
                "Erreur",
                f"Impossible de créer le fichier Excel:\n{str(e)}"
            )
