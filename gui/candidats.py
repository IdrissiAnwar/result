import customtkinter
from tkinter import messagebox, filedialog
import threading
import time
from datetime import datetime
from db.database import connect_db
from utils.import_export import importer_candidats_excel, exporter_candidats_pdf, exporter_candidats_excel

class CandidatsManager:
    """Gestionnaire moderne pour la gestion des candidats avec données dynamiques"""
    
    def __init__(self):
        self.current_concours_id = None
        self.candidats_data = []
        # Stockage des données dynamiques
        self.categories_data = []
        self.sous_categories_data = []
        self.specialites_data = []
        
    def afficher_candidats(self, content_area):
        """Interface moderne pour la gestion des candidats"""
        # Clear existing content
        for widget in content_area.winfo_children():
            widget.destroy()
            
        # Header section
        self.create_header_section(content_area)
        
        # Main content
        self.create_main_interface(content_area)
        
        # Load initial data
        self.charger_donnees_initiales()
    
    def create_header_section(self, parent):
        """Créer la section d'en-tête moderne"""
        header_frame = customtkinter.CTkFrame(
            parent,
            fg_color=("white", "gray18"),
            corner_radius=15,
            height=100
        )
        header_frame.pack(fill="x", pady=(0, 20))
        header_frame.pack_propagate(False)
        
        content_frame = customtkinter.CTkFrame(
            header_frame,
            fg_color="transparent"
        )
        content_frame.pack(fill="both", padx=30, pady=20)
        
        # Title and description
        title_label = customtkinter.CTkLabel(
            content_frame,
            text="🎓 Gestion des Candidats",
            font=("Arial", 24, "bold"),
            text_color=("black", "white")
        )
        title_label.pack(anchor="w")
        
        desc_label = customtkinter.CTkLabel(
            content_frame,
            text="Gérez les candidats par concours avec catégories dynamiques",
            font=("Arial", 14),
            text_color=("gray50", "gray70")
        )
        desc_label.pack(anchor="w", pady=(5, 0))
    
    def create_main_interface(self, parent):
        """Créer l'interface principale"""
        # Concours selection section
        self.create_concours_selection(parent)
        
        # Action buttons section
        self.create_action_buttons(parent)
        
        # Add candidate form with dynamic dropdowns
        self.create_add_form_with_dropdowns(parent)
        
        # Candidates list
        self.create_candidates_list(parent)
    
    def create_concours_selection(self, parent):
        """Section de sélection des concours"""
        selection_frame = customtkinter.CTkFrame(
            parent,
            fg_color=("white", "gray18"),
            corner_radius=15
        )
        selection_frame.pack(fill="x", pady=(0, 20))
        
        content_frame = customtkinter.CTkFrame(
            selection_frame,
            fg_color="transparent"
        )
        content_frame.pack(fill="x", padx=25, pady=20)
        
        # Label
        label = customtkinter.CTkLabel(
            content_frame,
            text="🎯 Sélectionner un concours :",
            font=("Arial", 16, "bold"),
            text_color=("black", "white")
        )
        label.pack(anchor="w", pady=(0, 10))
        
        # Dropdown
        self.concours_var = customtkinter.StringVar()
        self.concours_dropdown = customtkinter.CTkOptionMenu(
            content_frame,
            variable=self.concours_var,
            width=400,
            height=40,
            font=("Arial", 14),
            command=self.on_concours_change
        )
        self.concours_dropdown.pack(anchor="w")
        
        # Loading indicator
        self.concours_loading = customtkinter.CTkLabel(
            content_frame,
            text="⏳ Chargement des concours...",
            font=("Arial", 12),
            text_color=("gray50", "gray70")
        )
        self.concours_loading.pack(anchor="w", pady=(10, 0))
    
    def create_action_buttons(self, parent):
        """Boutons d'actions principales"""
        actions_frame = customtkinter.CTkFrame(
            parent,
            fg_color=("white", "gray18"),
            corner_radius=15
        )
        actions_frame.pack(fill="x", pady=(0, 20))
        
        content_frame = customtkinter.CTkFrame(
            actions_frame,
            fg_color="transparent"
        )
        content_frame.pack(fill="x", padx=25, pady=20)
        
        # Title
        title = customtkinter.CTkLabel(
            content_frame,
            text="⚡ Actions Rapides",
            font=("Arial", 16, "bold"),
            text_color=("black", "white")
        )
        title.pack(anchor="w", pady=(0, 15))
        
        # Buttons container
        buttons_frame = customtkinter.CTkFrame(
            content_frame,
            fg_color="transparent"
        )
        buttons_frame.pack(fill="x")
        
        # Import button
        self.import_btn = customtkinter.CTkButton(
            buttons_frame,
            text="📁 Importer Excel",
            width=150,
            height=40,
            font=("Arial", 14, "bold"),
            fg_color=("blue", "blue"),
            command=self.importer_candidats,
            state="disabled"
        )
        self.import_btn.pack(side="left", padx=(0, 15))
        
        # Export buttons
        self.export_pdf_btn = customtkinter.CTkButton(
            buttons_frame,
            text="📄 Export PDF",
            width=150,
            height=40,
            font=("Arial", 14, "bold"),
            fg_color=("green", "darkgreen"),
            command=lambda: self.exporter_candidats("pdf"),
            state="disabled"
        )
        self.export_pdf_btn.pack(side="left", padx=(0, 15))
        
        self.export_excel_btn = customtkinter.CTkButton(
            buttons_frame,
            text="📊 Export Excel",
            width=150,
            height=40,
            font=("Arial", 14, "bold"),
            fg_color=("orange", "darkorange"),
            command=lambda: self.exporter_candidats("excel"),
            state="disabled"
        )
        self.export_excel_btn.pack(side="left")
    
    def create_add_form_with_dropdowns(self, parent):
        """Formulaire d'ajout avec dropdowns dynamiques"""
        form_frame = customtkinter.CTkFrame(
            parent,
            fg_color=("white", "gray18"),
            corner_radius=15
        )
        form_frame.pack(fill="x", pady=(0, 20))
        
        content_frame = customtkinter.CTkFrame(
            form_frame,
            fg_color="transparent"
        )
        content_frame.pack(fill="x", padx=25, pady=20)
        
        # Title
        title = customtkinter.CTkLabel(
            content_frame,
            text="➕ Ajouter un Candidat",
            font=("Arial", 16, "bold"),
            text_color=("black", "white")
        )
        title.pack(anchor="w", pady=(0, 15))
        
        # Form grid
        form_grid = customtkinter.CTkFrame(
            content_frame,
            fg_color="transparent"
        )
        form_grid.pack(fill="x")
        
        # Configure grid
        form_grid.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)
        
        # Basic fields
        self.entry_username = customtkinter.CTkEntry(
            form_grid,
            placeholder_text="👤 Nom utilisateur",
            width=180,
            height=40,
            font=("Arial", 12)
        )
        self.entry_username.grid(row=0, column=0, padx=(0, 10), pady=5, sticky="ew")
        
        self.entry_tel = customtkinter.CTkEntry(
            form_grid,
            placeholder_text="📞 Téléphone",
            width=150,
            height=40,
            font=("Arial", 12)
        )
        self.entry_tel.grid(row=0, column=1, padx=(0, 10), pady=5, sticky="ew")
        
        self.entry_cin = customtkinter.CTkEntry(
            form_grid,
            placeholder_text="🆔 CIN",
            width=150,
            height=40,
            font=("Arial", 12)
        )
        self.entry_cin.grid(row=0, column=2, padx=(0, 10), pady=5, sticky="ew")
        
        self.entry_email = customtkinter.CTkEntry(
            form_grid,
            placeholder_text="✉️ Email",
            width=200,
            height=40,
            font=("Arial", 12)
        )
        self.entry_email.grid(row=0, column=3, columnspan=2, padx=(0, 10), pady=5, sticky="ew")
        
        # Dynamic dropdowns section
        dropdowns_label = customtkinter.CTkLabel(
            content_frame,
            text="📋 Classification (Optionnel)",
            font=("Arial", 14, "bold"),
            text_color=("black", "white")
        )
        dropdowns_label.pack(anchor="w", pady=(20, 10))
        
        dropdowns_grid = customtkinter.CTkFrame(
            content_frame,
            fg_color="transparent"
        )
        dropdowns_grid.pack(fill="x")
        dropdowns_grid.grid_columnconfigure((0, 1, 2), weight=1)
        
        # Category dropdown
        self.categorie_var = customtkinter.StringVar()
        self.categorie_dropdown = customtkinter.CTkOptionMenu(
            dropdowns_grid,
            variable=self.categorie_var,
            width=200,
            height=40,
            font=("Arial", 12),
            command=self.on_categorie_change
        )
        self.categorie_dropdown.grid(row=0, column=0, padx=(0, 10), pady=5, sticky="ew")
        self.categorie_dropdown.set("🏷️ Choisir catégorie")
        
        # Sub-category dropdown
        self.sous_categorie_var = customtkinter.StringVar()
        self.sous_categorie_dropdown = customtkinter.CTkOptionMenu(
            dropdowns_grid,
            variable=self.sous_categorie_var,
            width=200,
            height=40,
            font=("Arial", 12)
        )
        self.sous_categorie_dropdown.grid(row=0, column=1, padx=(0, 10), pady=5, sticky="ew")
        self.sous_categorie_dropdown.set("🎯 Sous-catégorie")
        self.sous_categorie_dropdown.configure(state="disabled")
        
        # Specialty dropdown
        self.specialite_var = customtkinter.StringVar()
        self.specialite_dropdown = customtkinter.CTkOptionMenu(
            dropdowns_grid,
            variable=self.specialite_var,
            width=200,
            height=40,
            font=("Arial", 12)
        )
        self.specialite_dropdown.grid(row=0, column=2, padx=(0, 0), pady=5, sticky="ew")
        self.specialite_dropdown.set("⭐ Spécialité")
        
        # Action buttons
        buttons_frame = customtkinter.CTkFrame(
            content_frame,
            fg_color="transparent"
        )
        buttons_frame.pack(fill="x", pady=(15, 0))
        
        self.add_btn = customtkinter.CTkButton(
            buttons_frame,
            text="➕ Ajouter Candidat",
            width=150,
            height=40,
            font=("Arial", 14, "bold"),
            fg_color=("green", "darkgreen"),
            command=self.ajouter_candidat,
            state="disabled"
        )
        self.add_btn.pack(side="left", padx=(0, 10))
        
        reset_btn = customtkinter.CTkButton(
            buttons_frame,
            text="🔄 Vider Formulaire",
            width=140,
            height=40,
            font=("Arial", 14),
            fg_color=("gray", "gray"),
            command=self.reset_form
        )
        reset_btn.pack(side="left")
    
    def create_candidates_list(self, parent):
        """Liste des candidats avec scroll moderne"""
        list_frame = customtkinter.CTkFrame(
            parent,
            fg_color=("white", "gray18"),
            corner_radius=15
        )
        list_frame.pack(fill="both", expand=True)
        
        # Header
        header_frame = customtkinter.CTkFrame(
            list_frame,
            fg_color="transparent"
        )
        header_frame.pack(fill="x", padx=25, pady=(20, 10))
        
        self.list_title = customtkinter.CTkLabel(
            header_frame,
            text="📋 Liste des Candidats",
            font=("Arial", 16, "bold"),
            text_color=("black", "white")
        )
        self.list_title.pack(side="left")
        
        self.count_label = customtkinter.CTkLabel(
            header_frame,
            text="",
            font=("Arial", 12),
            text_color=("gray50", "gray70")
        )
        self.count_label.pack(side="right")
        
        # Scrollable list
        self.scroll_frame = customtkinter.CTkScrollableFrame(
            list_frame,
            fg_color="transparent",
            height=400
        )
        self.scroll_frame.pack(fill="both", expand=True, padx=25, pady=(0, 25))
        
        # Empty state
        self.show_empty_state()
    
    def show_empty_state(self):
        """Afficher l'état vide"""
        empty_frame = customtkinter.CTkFrame(
            self.scroll_frame,
            fg_color="transparent"
        )
        empty_frame.pack(fill="x", pady=50)
        
        self.empty_label = customtkinter.CTkLabel(
            empty_frame,
            text="📋 Sélectionnez un concours pour voir les candidats",
            font=("Arial", 14),
            text_color=("gray50", "gray70")
        )
        self.empty_label.pack()
    
    # === Database Operations ===
    
    def charger_donnees_initiales(self):
        """Charger toutes les données initiales en arrière-plan"""
        def load_all_data():
            try:
                time.sleep(0.5)  # Simulation loading
                
                # Charger les données
                self.charger_categories()
                self.charger_specialites()
                self.charger_concours_initial()
                
            except Exception as e:
                self.show_error(f"Erreur lors du chargement initial : {e}")
        
        threading.Thread(target=load_all_data, daemon=True).start()
    
    def charger_categories(self):
        """Charger les catégories depuis la DB"""
        try:
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute("SELECT id_categorie, nom_categorie FROM categorie ORDER BY id_categorie ASC")
            self.categories_data = cursor.fetchall()
            conn.close()
            
            # Update dropdown
            self.update_categories_dropdown()
            
        except Exception as e:
            print(f"Erreur chargement catégories: {e}")
    
    def charger_sous_categories(self, id_categorie):
        """Charger les sous-catégories pour une catégorie donnée"""
        try:
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_sous_categorie, nom_sous_categorie 
                FROM sous_categorie 
                WHERE id_categorie = %s 
                ORDER BY id_sous_categorie ASC
            """, (id_categorie,))
            self.sous_categories_data = cursor.fetchall()
            conn.close()
            
            # Update dropdown
            self.update_sous_categories_dropdown()
            
        except Exception as e:
            print(f"Erreur chargement sous-catégories: {e}")
    
    def charger_specialites(self):
        """Charger les spécialités depuis la DB par ordre d'ID croissant"""
        try:
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute("SELECT id_specialite, nom_specialite FROM specialite ORDER BY id_specialite ASC")
            self.specialites_data = cursor.fetchall()
            conn.close()
            
            # Update dropdown
            self.update_specialites_dropdown()
            
        except Exception as e:
            print(f"Erreur chargement spécialités: {e}")
    
    def update_categories_dropdown(self):
        """Mettre à jour le dropdown des catégories"""
        if self.categories_data:
            values = [f"{row[0]} - {row[1]}" for row in self.categories_data]
            self.categorie_dropdown.configure(values=values)
        else:
            self.categorie_dropdown.configure(values=["Aucune catégorie"])
    
    def update_sous_categories_dropdown(self):
        """Mettre à jour le dropdown des sous-catégories"""
        if self.sous_categories_data:
            values = [f"{row[0]} - {row[1]}" for row in self.sous_categories_data]
            self.sous_categorie_dropdown.configure(values=values, state="normal")
            self.sous_categorie_dropdown.set("🎯 Choisir sous-catégorie")
        else:
            self.sous_categorie_dropdown.configure(values=["Aucune sous-catégorie"], state="disabled")
            self.sous_categorie_dropdown.set("🎯 Aucune sous-catégorie")
    
    def update_specialites_dropdown(self):
        """Mettre à jour le dropdown des spécialités"""
        if self.specialites_data:
            values = [f"{row[0]} - {row[1]}" for row in self.specialites_data]
            self.specialite_dropdown.configure(values=values)
        else:
            self.specialite_dropdown.configure(values=["Aucune spécialité"])
    
    def on_categorie_change(self, choice):
        """Gestionnaire de changement de catégorie"""
        if not choice or "Choisir" in choice or "Aucune" in choice:
            return
        
        try:
            # Extract ID from choice
            id_categorie = choice.split(" - ")[0]
            
            # Load sub-categories
            self.charger_sous_categories(id_categorie)
            
        except Exception as e:
            print(f"Erreur changement catégorie: {e}")
    
    def charger_concours_initial(self):
        """Charger la liste des concours"""
        try:
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute("SELECT id_concours, titre FROM concours ORDER BY titre")
            concours_liste = cursor.fetchall()
            conn.close()
            
            # Update UI on main thread
            self.update_concours_dropdown(concours_liste)
            
        except Exception as e:
            self.show_error(f"Erreur lors du chargement des concours : {e}")
    
    def update_concours_dropdown(self, concours_liste):
        """Mettre à jour le dropdown des concours"""
        self.concours_loading.pack_forget()
        
        if concours_liste:
            # Store concours data for reference
            self.concours_data = {str(row[0]): row[1] for row in concours_liste}
            
            # Update dropdown values
            values = [f"{row[0]} - {row[1]}" for row in concours_liste]
            self.concours_dropdown.configure(values=values)
            
            # Set placeholder
            self.concours_dropdown.set("Choisir un concours...")
        else:
            self.concours_dropdown.configure(values=["Aucun concours disponible"])
            self.concours_dropdown.set("Aucun concours disponible")
    
    def on_concours_change(self, choice):
        """Gestionnaire de changement de concours"""
        if not choice or "Choisir" in choice or "Aucun" in choice:
            return
            
        try:
            # Extract ID from choice
            self.current_concours_id = choice.split(" - ")[0]
            
            # Enable buttons
            self.enable_form_controls()
            
            # Load candidates
            self.charger_candidats_par_concours()
            
        except Exception as e:
            self.show_error(f"Erreur lors de la sélection du concours : {e}")
    
    def enable_form_controls(self):
        """Activer les contrôles du formulaire"""
        self.add_btn.configure(state="normal")
        self.import_btn.configure(state="normal")
        self.export_pdf_btn.configure(state="normal")
        self.export_excel_btn.configure(state="normal")
    
    def charger_candidats_par_concours(self):
        """Charger les candidats du concours sélectionné"""
        # Clear existing widgets
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
        
        # Show loading
        loading_label = customtkinter.CTkLabel(
            self.scroll_frame,
            text="⏳ Chargement des candidats...",
            font=("Arial", 14),
            text_color=("gray50", "gray70")
        )
        loading_label.pack(pady=50)
        
        def load_candidates():
            try:
                conn = connect_db()
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT c.id_candi, c.username, c.N_Tel, c.categorie, c.cin, c.email
                    FROM candidat c
                    JOIN concours_candidat cc ON c.id_candi = cc.id_candi
                    WHERE cc.id_concours = %s
                    ORDER BY c.username
                """, (self.current_concours_id,))
                candidats = cursor.fetchall()
                conn.close()
                
                # Update UI on main thread
                self.display_candidates(candidats)
                
            except Exception as e:
                self.show_error(f"Erreur lors du chargement des candidats : {e}")
        
        threading.Thread(target=load_candidates, daemon=True).start()
    
    def display_candidates(self, candidats):
        """Afficher la liste des candidats"""
        # Clear loading
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
        
        self.candidats_data = candidats
        
        # Update count
        count_text = f"({len(candidats)} candidat{'s' if len(candidats) != 1 else ''})"
        self.count_label.configure(text=count_text)
        
        if not candidats:
            self.show_empty_candidates()
            return
        
        # Display candidates
        for candidat in candidats:
            self.create_candidate_card(candidat)
    
    def show_empty_candidates(self):
        """Afficher l'état vide pour les candidats"""
        empty_frame = customtkinter.CTkFrame(
            self.scroll_frame,
            fg_color="transparent"
        )
        empty_frame.pack(fill="x", pady=50)
        
        customtkinter.CTkLabel(
            empty_frame,
            text="📭 Aucun candidat inscrit à ce concours",
            font=("Arial", 14),
            text_color=("gray50", "gray70")
        ).pack()
    
    def create_candidate_card(self, candidat):
        """Créer une carte candidat moderne"""
        id_candi, username, tel, categorie, cin, email = candidat
        
        card = customtkinter.CTkFrame(
            self.scroll_frame,
            fg_color=("gray95", "gray25"),
            corner_radius=10,
            height=80
        )
        card.pack(fill="x", pady=5, padx=10)
        card.pack_propagate(False)
        
        # Content frame
        content_frame = customtkinter.CTkFrame(
            card,
            fg_color="transparent"
        )
        content_frame.pack(fill="both", padx=20, pady=15)
        
        # Left side - Info
        info_frame = customtkinter.CTkFrame(
            content_frame,
            fg_color="transparent"
        )
        info_frame.pack(side="left", fill="both", expand=True)
        
        # Name and category
        name_frame = customtkinter.CTkFrame(
            info_frame,
            fg_color="transparent"
        )
        name_frame.pack(fill="x")
        
        customtkinter.CTkLabel(
            name_frame,
            text=f"👤 {username}",
            font=("Arial", 14, "bold"),
            text_color=("black", "white"),
            anchor="w"
        ).pack(side="left")
        
        customtkinter.CTkLabel(
            name_frame,
            text=f"📋 {categorie or 'Non classé'}",
            font=("Arial", 12),
            text_color=("blue", "lightblue"),
            anchor="w"
        ).pack(side="left", padx=(20, 0))
        
        # Contact info
        contact_frame = customtkinter.CTkFrame(
            info_frame,
            fg_color="transparent"
        )
        contact_frame.pack(fill="x", pady=(5, 0))
        
        contact_text = f"📞 {tel} • 🆔 {cin} • ✉️ {email}"
        customtkinter.CTkLabel(
            contact_frame,
            text=contact_text,
            font=("Arial", 11),
            text_color=("gray50", "gray70"),
            anchor="w"
        ).pack(side="left")
        
        # Right side - Actions
        actions_frame = customtkinter.CTkFrame(
            content_frame,
            fg_color="transparent"
        )
        actions_frame.pack(side="right")
        
        # Edit button
        edit_btn = customtkinter.CTkButton(
            actions_frame,
            text="✏️",
            width=40,
            height=30,
            font=("Arial", 12),
            fg_color=("blue", "blue"),
            command=lambda: self.modifier_candidat(id_candi)
        )
        edit_btn.pack(side="left", padx=(0, 5))
        
        # Delete button
        delete_btn = customtkinter.CTkButton(
            actions_frame,
            text="🗑️",
            width=40,
            height=30,
            font=("Arial", 12),
            fg_color=("red", "darkred"),
            command=lambda: self.supprimer_candidat_du_concours(id_candi)
        )
        delete_btn.pack(side="left")
    
    def ajouter_candidat(self):
        """Ajouter un nouveau candidat avec classification optionnelle"""
        # Get form data
        username = self.entry_username.get().strip()
        tel = self.entry_tel.get().strip()
        cin = self.entry_cin.get().strip()
        email = self.entry_email.get().strip()
        
        # Get classification data (optional)
        categorie_choice = self.categorie_var.get()
        sous_categorie_choice = self.sous_categorie_var.get()
        specialite_choice = self.specialite_var.get()
        
        # Build category string
        categorie_parts = []
        if categorie_choice and "Choisir" not in categorie_choice:
            categorie_parts.append(categorie_choice.split(" - ")[1])
            
        if sous_categorie_choice and "Choisir" not in sous_categorie_choice and "Aucune" not in sous_categorie_choice:
            categorie_parts.append(sous_categorie_choice.split(" - ")[1])
            
        if specialite_choice and "Spécialité" not in specialite_choice and "Aucune" not in specialite_choice:
            categorie_parts.append(specialite_choice.split(" - ")[1])
        
        categorie = " > ".join(categorie_parts) if categorie_parts else None
        
        # Validation
        if not all([username, tel, cin, email]):
            self.show_warning("Les champs de base (nom, téléphone, CIN, email) sont obligatoires.")
            return
        
        if not self.current_concours_id:
            self.show_warning("Sélectionnez un concours avant d'ajouter un candidat.")
            return
        
        # Validate email format
        import re
        if not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
            self.show_warning("Format d'email invalide.")
            return
        
        try:
            conn = connect_db()
            cursor = conn.cursor()
            
            # Check for duplicates
            cursor.execute("SELECT id_candi FROM candidat WHERE email = %s OR cin = %s", (email, cin))
            if cursor.fetchone():
                self.show_warning("Un candidat avec cet email ou CIN existe déjà.")
                conn.close()
                return
            
            # Insert candidate
            cursor.execute("""
                INSERT INTO candidat (username, N_Tel, categorie, cin, email)
                VALUES (%s, %s, %s, %s, %s)
            """, (username, tel, categorie, cin, email))
            
            id_candi = cursor.lastrowid
            
            # Link to contest
            cursor.execute("""
                INSERT INTO concours_candidat (id_concours, id_candi)
                VALUES (%s, %s)
            """, (self.current_concours_id, id_candi))
            
            conn.commit()
            conn.close()
            
            self.show_success("Candidat ajouté avec succès!")
            self.reset_form()
            self.charger_candidats_par_concours()
            
        except Exception as e:
            self.show_error(f"Erreur lors de l'ajout : {e}")
        def modifier_candidat(self, id_candidat):
            """Modifier un candidat existant"""
            try:
                conn = connect_db()
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT username, N_Tel, categorie, cin, email
                    FROM candidat WHERE id_candi = %s
                """, (id_candidat,))
                candidat = cursor.fetchone()
                conn.close()
                
                if not candidat:
                    self.show_error("Candidat non trouvé.")
                    return
                
                # Create edit dialog
                self.create_edit_dialog(id_candidat, candidat)
                
            except Exception as e:
                self.show_error(f"Erreur lors du chargement du candidat : {e}")
    
    def create_edit_dialog(self, id_candidat, candidat_data):
        """Créer une fenêtre d'édition moderne"""
        dialog = customtkinter.CTkToplevel()
        dialog.title("Modifier le Candidat")
        dialog.geometry("500x400")
        dialog.transient()
        dialog.grab_set()
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (dialog.winfo_screenheight() // 2) - (400 // 2)
        dialog.geometry(f"500x400+{x}+{y}")
        
        # Main frame
        main_frame = customtkinter.CTkFrame(dialog, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        customtkinter.CTkLabel(
            main_frame,
            text="✏️ Modifier le Candidat",
            font=("Arial", 18, "bold")
        ).pack(pady=(0, 20))
        
        # Form fields
        fields = [
            ("👤 Nom d'utilisateur", candidat_data[0]),
            ("📞 Téléphone", candidat_data[1]),
            ("📋 Catégorie", candidat_data[2]),
            ("🆔 CIN", candidat_data[3]),
            ("✉️ Email", candidat_data[4])
        ]
        
        entries = []
        for label_text, value in fields:
            customtkinter.CTkLabel(
                main_frame,
                text=label_text,
                font=("Arial", 12, "bold"),
                anchor="w"
            ).pack(fill="x", pady=(10, 5))
            
            entry = customtkinter.CTkEntry(
                main_frame,
                height=40,
                font=("Arial", 12)
            )
            entry.pack(fill="x", pady=(0, 5))
            entry.insert(0, value or "")
            entries.append(entry)
        
        # Buttons
        button_frame = customtkinter.CTkFrame(main_frame, fg_color="transparent")
        button_frame.pack(fill="x", pady=20)
        
        def save_changes():
            values = [entry.get().strip() for entry in entries]
            if not all([values[0], values[1], values[3], values[4]]):  # username, tel, cin, email required
                self.show_warning("Les champs de base sont obligatoires.")
                return
            
            try:
                conn = connect_db()
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE candidat
                    SET username = %s, N_Tel = %s, categorie = %s, cin = %s, email = %s
                    WHERE id_candi = %s
                """, (*values, id_candidat))
                conn.commit()
                conn.close()
                
                self.show_success("Candidat modifié avec succès!")
                dialog.destroy()
                self.charger_candidats_par_concours()
                
            except Exception as e:
                self.show_error(f"Erreur lors de la modification : {e}")
        
        customtkinter.CTkButton(
            button_frame,
            text="💾 Sauvegarder",
            command=save_changes,
            height=40,
            font=("Arial", 12, "bold"),
            fg_color=("green", "darkgreen")
        ).pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        customtkinter.CTkButton(
            button_frame,
            text="❌ Annuler",
            command=dialog.destroy,
            height=40,
            font=("Arial", 12, "bold"),
            fg_color=("gray", "gray")
        ).pack(side="left", fill="x", expand=True)
    
    def supprimer_candidat_du_concours(self, id_candidat):
        """Supprimer un candidat du concours"""
        result = messagebox.askyesno(
            "Confirmation",
            "Êtes-vous sûr de vouloir retirer ce candidat du concours ?\n\n"
            "Cette action ne supprimera pas le candidat de la base de données, "
            "seulement de ce concours."
        )
        
        if not result:
            return
        
        try:
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute("""
                DELETE FROM concours_candidat
                WHERE id_concours = %s AND id_candi = %s
            """, (self.current_concours_id, id_candidat))
            conn.commit()
            conn.close()
            
            self.show_success("Candidat retiré du concours.")
            self.charger_candidats_par_concours()
            
        except Exception as e:
            self.show_error(f"Erreur lors de la suppression : {e}")
    
    def importer_candidats(self):
        """🔧 FONCTION CORRIGÉE - Importer des candidats depuis Excel"""
        if not self.current_concours_id:
            self.show_warning("Sélectionnez un concours avant d'importer.")
            return
        
        file_path = filedialog.askopenfilename(
            title="Sélectionner le fichier Excel",
            filetypes=[("Fichiers Excel", "*.xlsx *.xls"), ("Tous les fichiers", "*.*")]
        )
        
        if not file_path:
            return
        
        try:
            # Show progress dialog
            progress_dialog = self.create_progress_dialog("Import en cours...")
            
            def import_data():
                try:
                    # 🔧 CORRECTION : Utiliser correctement return_data=True
                    resultat, candidats = importer_candidats_excel(file_path, return_data=True)
                    
                    # Vérifier si l'import a réussi
                    if not candidats or "Erreur" in resultat:
                        progress_dialog.destroy()
                        self.show_error(f"Erreur lors de l'import : {resultat}")
                        return
                    
                    imported_count = 0
                    errors_count = 0
                    
                    conn = connect_db()
                    cursor = conn.cursor()
                    
                    for candidat_data in candidats:
                        try:
                            # 🔧 VALIDATION des données avant insertion
                            if len(candidat_data) < 5:
                                errors_count += 1
                                continue
                                
                            username, tel, categorie, cin, email = candidat_data[:5]
                            
                            # Validation des champs obligatoires
                            if not all([username, tel, cin, email]):
                                errors_count += 1
                                continue
                            
                            # Vérifier les doublons
                            cursor.execute("""
                                SELECT id_candi FROM candidat 
                                WHERE email = %s OR cin = %s
                            """, (email, cin))
                            
                            if cursor.fetchone():
                                errors_count += 1
                                continue
                            
                            # Insert candidate
                            cursor.execute("""
                                INSERT INTO candidat (username, N_Tel, categorie, cin, email)
                                VALUES (%s, %s, %s, %s, %s)
                            """, (username, tel, categorie, cin, email))
                            
                            id_candi = cursor.lastrowid
                            
                            # Link to contest
                            cursor.execute("""
                                INSERT INTO concours_candidat (id_concours, id_candi)
                                VALUES (%s, %s)
                            """, (self.current_concours_id, id_candi))
                            
                            imported_count += 1
                            
                        except Exception as e:
                            print(f"Erreur sur candidat : {e}")
                            errors_count += 1
                            continue
                    
                    conn.commit()
                    conn.close()
                    
                    # Update UI
                    progress_dialog.destroy()
                    
                    # Message de résultat détaillé
                    if imported_count > 0:
                        message = f"✅ {imported_count} candidat(s) importé(s) avec succès!"
                        if errors_count > 0:
                            message += f"\n⚠️ {errors_count} ligne(s) ignorée(s) (doublons ou données invalides)"
                        self.show_success(message)
                        self.charger_candidats_par_concours()
                    else:
                        self.show_warning("Aucun candidat valide importé. Vérifiez le format du fichier.")
                    
                except Exception as e:
                    progress_dialog.destroy()
                    self.show_error(f"Erreur lors de l'import : {e}")
            
            threading.Thread(target=import_data, daemon=True).start()
            
        except Exception as e:
            self.show_error(f"Erreur lors de l'ouverture du fichier : {e}")
    
    def exporter_candidats(self, format_type):
        """🔧 FONCTION CORRIGÉE - Exporter les candidats (PDF ou Excel)"""
        if not self.candidats_data:
            self.show_warning("Aucun candidat à exporter.")
            return
        
        try:
            # Get contest name
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute("SELECT titre FROM concours WHERE id_concours = %s", 
                          (self.current_concours_id,))
            result = cursor.fetchone()
            concours_nom = result[0] if result else "Concours_Inconnu"
            conn.close()
            
            # 🔧 CORRECTION : Préparer les données correctement (exclure l'ID)
            export_data = []
            for candidat in self.candidats_data:
                # candidat = (id_candi, username, tel, categorie, cin, email)
                # On exclut l'ID (index 0)
                export_data.append(candidat[1:])  # (username, tel, categorie, cin, email)
            
            # Show progress
            progress_dialog = self.create_progress_dialog(f"Export {format_type.upper()} en cours...")
            
            def export_data_thread():
                try:
                    if format_type == "pdf":
                        result_path = exporter_candidats_pdf(export_data, nom_concours=concours_nom)
                    else:
                        result_path = exporter_candidats_excel(export_data, nom_concours=concours_nom)
                    
                    progress_dialog.destroy()
                    
                    # 🔧 VALIDATION du résultat
                    if result_path and (result_path.endswith('.pdf') or result_path.endswith('.xlsx')):
                        self.show_success(f"✅ Fichier {format_type.upper()} généré avec succès!\n📁 {result_path}")
                    elif "annulé" in str(result_path).lower():
                        pass  # L'utilisateur a annulé, pas d'erreur
                    else:
                        self.show_error(f"❌ Erreur lors de l'export : {result_path}")
                        
                except Exception as e:
                    progress_dialog.destroy()
                    self.show_error(f"❌ Erreur lors de l'export : {e}")
            
            threading.Thread(target=export_data_thread, daemon=True).start()
            
        except Exception as e:
            self.show_error(f"❌ Erreur lors de l'export : {e}")
    
    def create_progress_dialog(self, message):
        """Créer une boîte de dialogue de progression"""
        dialog = customtkinter.CTkToplevel()
        dialog.title("Traitement")
        dialog.geometry("300x150")
        dialog.transient()
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (300 // 2)
        y = (dialog.winfo_screenheight() // 2) - (150 // 2)
        dialog.geometry(f"300x150+{x}+{y}")
        
        # Content
        customtkinter.CTkLabel(
            dialog,
            text=message,
            font=("Arial", 14),
            wraplength=250
        ).pack(expand=True)
        
        # Progress bar
        progress = customtkinter.CTkProgressBar(dialog)
        progress.pack(pady=20, padx=40, fill="x")
        progress.set(0.5)  # Indeterminate
        
        return dialog
    
    def reset_form(self):
        """Réinitialiser le formulaire"""
        self.entry_username.delete(0, "end")
        self.entry_tel.delete(0, "end")
        self.entry_cin.delete(0, "end")
        self.entry_email.delete(0, "end")
        
        # Reset dropdowns
        self.categorie_dropdown.set("🏷️ Choisir catégorie")
        self.sous_categorie_dropdown.set("🎯 Sous-catégorie")
        self.sous_categorie_dropdown.configure(state="disabled")
        self.specialite_dropdown.set("⭐ Spécialité")
    
    # === Message Methods ===
    
    def show_success(self, message):
        """Afficher un message de succès"""
        messagebox.showinfo("✅ Succès", message)
    
    def show_error(self, message):
        """Afficher un message d'erreur"""
        messagebox.showerror("❌ Erreur", message)
    
    def show_warning(self, message):
        """Afficher un avertissement"""
        messagebox.showwarning("⚠️ Attention", message)

# Instance globale pour la compatibilité
candidats_manager = CandidatsManager()

def afficher_candidats(contenu_frame):
    """Point d'entrée pour la compatibilité avec l'interface existante"""
    candidats_manager.afficher_candidats(contenu_frame)