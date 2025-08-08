import customtkinter
from tkinter import messagebox
import threading
import time
from db.database import connect_db
from utils.hashing import hash_password

class ModernAdminsManager:
    def __init__(self, content_area, admin_actuel):
        self.content_area = content_area
        self.admin_actuel = admin_actuel
        self.admins_data = []
        self.etablissements_data = []
        self.edit_forms = {}  # Track edit forms by admin ID
        self.setup_ui()
        self.load_etablissements_data()
        self.load_admins_data()
    
    def load_etablissements_data(self):
        conn = connect_db()
        cursor = conn.cursor(dictionary=True)  # Important
        cursor.execute("SELECT id_etablissement, nom_etablissement FROM etablissements ORDER BY nom_etablissement")
        self.etablissements_data = cursor.fetchall()

    
    def setup_ui(self):
        """Initialize the modern admins UI"""
        # Clear content area
        for widget in self.content_area.winfo_children():
            widget.destroy()
        
        # Header section with welcome message
        self.create_header_section()
        
        # Add admin form section
        self.create_add_admin_section()
        
        # Admins list section
        self.create_admins_list_section()
    
    def create_header_section(self):
        """Create modern header section"""
        header_frame = customtkinter.CTkFrame(
            self.content_area,
            fg_color=("white", "gray18"),
            corner_radius=15
        )
        header_frame.pack(fill="x", pady=(0, 20))
        
        header_content = customtkinter.CTkFrame(
            header_frame,
            fg_color="transparent"
        )
        header_content.pack(fill="x", padx=30, pady=25)
        
        # Title and description
        title_label = customtkinter.CTkLabel(
            header_content,
            text="👨‍💼 Gestion des Administrateurs",
            font=("Arial", 20, "bold"),
            text_color=("black", "white")
        )
        title_label.pack(anchor="w")
        
        subtitle_label = customtkinter.CTkLabel(
            header_content,
            text="Gérez les comptes administrateurs, leurs rôles (admin, root, super) et établissements",
            font=("Arial", 14),
            text_color=("gray50", "gray70")
        )
        subtitle_label.pack(anchor="w", pady=(5, 0))
    
    def create_add_admin_section(self):
        """Create add admin section with modern styling"""
        # Add button
        add_button_frame = customtkinter.CTkFrame(
            self.content_area,
            fg_color="transparent"
        )
        add_button_frame.pack(fill="x", pady=(0, 20))
        
        self.add_button = customtkinter.CTkButton(
            add_button_frame,
            text="➕ Ajouter un Administrateur",
            font=("Arial", 14, "bold"),
            corner_radius=12,
            height=45,
            fg_color=("blue", "blue"),
            hover_color=("darkblue", "darkblue"),
            command=self.toggle_add_form
        )
        self.add_button.pack(anchor="w")
        
        # Add form (initially hidden)
        self.add_form_frame = customtkinter.CTkFrame(
            self.content_area,
            fg_color=("white", "gray18"),
            corner_radius=15
        )
        self.add_form_frame.pack(fill="x", pady=(0, 20))
        self.add_form_frame.pack_forget()  # Initially hidden
        
        self.create_add_form()
    
    def create_add_form(self):
        """Create the add admin form with etablissement selection"""
        # Form title
        form_title = customtkinter.CTkLabel(
            self.add_form_frame,
            text="📝 Nouveau Administrateur",
            font=("Arial", 16, "bold"),
            text_color=("black", "white")
        )
        form_title.pack(pady=(20, 15))
        
        # Form container
        form_container = customtkinter.CTkFrame(
            self.add_form_frame,
            fg_color="transparent"
        )
        form_container.pack(fill="x", padx=30, pady=(0, 20))
        
        # Configure grid - now 4 columns
        form_container.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        # Username field
        username_label = customtkinter.CTkLabel(
            form_container,
            text="Nom d'utilisateur:",
            font=("Arial", 12, "bold"),
            text_color=("black", "white")
        )
        username_label.grid(row=0, column=0, sticky="w", pady=(0, 5))
        
        self.add_username_entry = customtkinter.CTkEntry(
            form_container,
            placeholder_text="Entrez le nom d'utilisateur",
            font=("Arial", 12),
            height=35,
            corner_radius=8
        )
        self.add_username_entry.grid(row=1, column=0, sticky="ew", padx=(0, 10))
        
        # Password field
        password_label = customtkinter.CTkLabel(
            form_container,
            text="Mot de passe:",
            font=("Arial", 12, "bold"),
            text_color=("black", "white")
        )
        password_label.grid(row=0, column=1, sticky="w", pady=(0, 5))
        
        self.add_password_entry = customtkinter.CTkEntry(
            form_container,
            placeholder_text="Entrez le mot de passe",
            font=("Arial", 12),
            height=35,
            corner_radius=8,
            show="*"
        )
        self.add_password_entry.grid(row=1, column=1, sticky="ew", padx=(5, 10))
        
        # Role field
        role_label = customtkinter.CTkLabel(
            form_container,
            text="Rôle:",
            font=("Arial", 12, "bold"),
            text_color=("black", "white")
        )
        role_label.grid(row=0, column=2, sticky="w", pady=(0, 5))
        
        self.add_role_menu = customtkinter.CTkOptionMenu(
            form_container,
            values=["admin", "root", "super"],
            font=("Arial", 12),
            height=35,
            corner_radius=8,
            command=self.on_role_change_add
        )
        self.add_role_menu.set("admin")
        self.add_role_menu.grid(row=1, column=2, sticky="ew", padx=(5, 10))
        
        # Etablissement field
        etablissement_label = customtkinter.CTkLabel(
            form_container,
            text="Établissement:",
            font=("Arial", 12, "bold"),
            text_color=("black", "white")
        )
        etablissement_label.grid(row=0, column=3, sticky="w", pady=(0, 5))
        
        # Prepare etablissement options
        etablissement_options = self.get_etablissements_for_role("admin")
        
        self.add_etablissement_menu = customtkinter.CTkOptionMenu(
            form_container,
            values=etablissement_options,
            font=("Arial", 12),
            height=35,
            corner_radius=8
        )
        if etablissement_options and not etablissement_options[0].startswith("❌"):
            self.add_etablissement_menu.set(etablissement_options[0])
        self.add_etablissement_menu.grid(row=1, column=3, sticky="ew", padx=(5, 0))
        
        # Buttons
        buttons_frame = customtkinter.CTkFrame(
            form_container,
            fg_color="transparent"
        )
        buttons_frame.grid(row=2, column=0, columnspan=4, pady=(20, 0))
        
        save_button = customtkinter.CTkButton(
            buttons_frame,
            text="💾 Enregistrer",
            font=("Arial", 12, "bold"),
            corner_radius=8,
            height=35,
            fg_color=("green", "darkgreen"),
            hover_color=("darkgreen", "green"),
            command=self.add_admin
        )
        save_button.pack(side="left", padx=(0, 10))
        
        cancel_button = customtkinter.CTkButton(
            buttons_frame,
            text="❌ Annuler",
            font=("Arial", 12, "bold"),
            corner_radius=8,
            height=35,
            fg_color=("gray", "gray"),
            hover_color=("darkgray", "lightgray"),
            command=self.toggle_add_form
        )
        cancel_button.pack(side="left")
    
    def get_etablissements_for_role(self, role):
        """Get appropriate etablissements based on role"""
        if not self.etablissements_data:
            return ["❌ Aucun établissement trouvé"]
        
        etablissement_options = []
        
        if role == "super":
            # Super admin peut gérer tous les établissements
            etablissement_options = ["TOUS LES ETABLISSEMENTS"]
            for etab in self.etablissements_data:
                etablissement_options.append(etab['nom_etablissement'])
        else:
            # Admin et root : seulement les établissements spécifiques
            for etab in self.etablissements_data:
                etablissement_options.append(etab['nom_etablissement'])
        
        return etablissement_options if etablissement_options else ["❌ Aucun établissement disponible"]
    
    def on_role_change_add(self, selected_role):
        """Callback when role changes in add form"""
        # Mettre à jour les options d'établissement selon le rôle
        new_options = self.get_etablissements_for_role(selected_role)
        self.add_etablissement_menu.configure(values=new_options)
        if new_options and not new_options[0].startswith("❌"):
            self.add_etablissement_menu.set(new_options[0])
    
    def create_admins_list_section(self):
        """Create admins list section"""
        self.list_frame = customtkinter.CTkFrame(
            self.content_area,
            fg_color=("white", "gray18"),
            corner_radius=15
        )
        self.list_frame.pack(fill="both", expand=True)
        
        # List header
        list_header = customtkinter.CTkLabel(
            self.list_frame,
            text="📋 Liste des Administrateurs",
            font=("Arial", 16, "bold"),
            text_color=("black", "white")
        )
        list_header.pack(pady=(20, 15))
        
        # Loading indicator
        self.loading_frame = customtkinter.CTkFrame(
            self.list_frame,
            fg_color="transparent"
        )
        self.loading_frame.pack(fill="both", expand=True, pady=20)
        
        self.loading_label = customtkinter.CTkLabel(
            self.loading_frame,
            text="⏳ Chargement des administrateurs...",
            font=("Arial", 14),
            text_color=("gray50", "gray70")
        )
        self.loading_label.pack(expand=True)
        
        # Content container (will replace loading)
        self.admins_container = customtkinter.CTkScrollableFrame(
            self.list_frame,
            fg_color="transparent"
        )
    
    def load_admins_data(self):
        """Load admins data with etablissement info in background"""
        def load_data():
            time.sleep(0.3)  # Simulate loading
            
            try:
                conn = connect_db()
                cursor = conn.cursor(dictionary=True)
                cursor.execute("""
                    SELECT 
                        a.id_admin, 
                        a.username, 
                        a.role, 
                        a.id_etablissement,
                        nom_etablissement
                    FROM admin a
                    LEFT JOIN etablissements e ON a.id_etablissement = e.id_etablissement
                    ORDER BY 
                        CASE 
                            WHEN a.role = 'super' THEN 1
                            WHEN a.role = 'root' THEN 2
                            WHEN a.role = 'admin' THEN 3
                        END,
                        nom_etablissement,
                        a.username
                """)
                admins = cursor.fetchall()
                
                
                
                # Update UI on main thread
                self.content_area.after(0, self.display_admins_list, admins)
                
            except Exception as e:
                print(f"❌ Erreur chargement admins: {e}")
                self.content_area.after(0, self.show_error, f"Erreur de chargement: {str(e)}")
            finally:
                if conn:
                    conn.close()
        
        threading.Thread(target=load_data, daemon=True).start()
    
    def display_admins_list(self, admins):
        """Display admins list with modern cards including etablissement info"""
        self.admins_data = admins
        
        # Hide loading and show content
        self.loading_frame.pack_forget()
        self.admins_container.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Clear existing content
        for widget in self.admins_container.winfo_children():
            widget.destroy()
        
        if not admins:
            # No admins found
            no_data_label = customtkinter.CTkLabel(
                self.admins_container,
                text="📭 Aucun administrateur trouvé",
                font=("Arial", 16),
                text_color=("gray50", "gray70")
            )
            no_data_label.pack(pady=50)
            return
        
        # Create admin cards
        for admin in admins:
            self.create_admin_card(admin)
    
    def get_role_info(self, role):
        """Get role display information"""
        role_info = {
            "super": {
                "icon": "👑",
                "name": "SUPER",
                "color": ("purple", "darkmagenta"),
                "description": "Accès total"
            },
            "root": {
                "icon": "🔑",
                "name": "ROOT",
                "color": ("orange", "darkorange"),
                "description": "Admin principal établissement"
            },
            "admin": {
                "icon": "👤",
                "name": "ADMIN",
                "color": ("blue", "darkblue"),
                "description": "Administrateur standard"
            }
        }
        return role_info.get(role, role_info["admin"])
    
    def create_admin_card(self, admin):
        """Create individual admin card with etablissement info"""
        role_info = self.get_role_info(admin['role'])
        
        # Main card
        card = customtkinter.CTkFrame(
            self.admins_container,
            fg_color=("gray95", "gray20"),
            corner_radius=12,
            height=120  # Increased height for role info
        )
        card.pack(fill="x", pady=5)
        
        # Card content
        card_content = customtkinter.CTkFrame(
            card,
            fg_color="transparent"
        )
        card_content.pack(fill="both", expand=True, padx=20, pady=15)
        
        # Left side - Admin info
        info_frame = customtkinter.CTkFrame(
            card_content,
            fg_color="transparent"
        )
        info_frame.pack(side="left", fill="y")
        
        # Admin avatar and info
        avatar_info_frame = customtkinter.CTkFrame(
            info_frame,
            fg_color="transparent"
        )
        avatar_info_frame.pack(fill="x")
        
        # Avatar
        avatar = customtkinter.CTkFrame(
            avatar_info_frame,
            width=55,
            height=55,
            corner_radius=27,
            fg_color=role_info["color"]
        )
        avatar.pack(side="left", padx=(0, 15))
        
        avatar_label = customtkinter.CTkLabel(
            avatar,
            text=role_info["icon"],
            font=("Arial", 20),
            text_color="white"
        )
        avatar_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # Info text
        info_text_frame = customtkinter.CTkFrame(
            avatar_info_frame,
            fg_color="transparent"
        )
        info_text_frame.pack(side="left", fill="y")
        
        # Username
        username_label = customtkinter.CTkLabel(
            info_text_frame,
            text=f"👤 {admin['username']}",
            font=("Arial", 15, "bold"),
            text_color=("black", "white"),
            anchor="w"
        )
        username_label.pack(anchor="w")
        
        # Role badge with description
        role_badge_frame = customtkinter.CTkFrame(
            info_text_frame,
            fg_color="transparent"
        )
        role_badge_frame.pack(anchor="w", pady=(3, 0))
        
        role_label = customtkinter.CTkLabel(
            role_badge_frame,
            text=role_info["name"],
            font=("Arial", 10, "bold"),
            text_color="white",
            fg_color=role_info["color"],
            corner_radius=10,
            width=60,
            height=22
        )
        role_label.pack(side="left", padx=(0, 8))
        
        role_desc_label = customtkinter.CTkLabel(
            role_badge_frame,
            text=role_info["description"],
            font=("Arial", 9, "italic"),
            text_color=("gray60", "gray60")
        )
        role_desc_label.pack(side="left")
        
        # Etablissement info with special formatting
        etab_name = admin.get('nom_etablissement', 'Aucun établissement')
        if admin['role'] == 'super':
            etablissement_text = f"🌐 ACCÈS GLOBAL"
            etab_color = ("purple", "purple")
        elif admin['role'] == 'root':
            etablissement_text = f"🏛️ {etab_name} (ROOT)"
            etab_color = ("orange", "orange")
        else:
            etablissement_text = f"🏛️ {etab_name}"
            etab_color = ("gray60", "gray60")
        
        etablissement_label = customtkinter.CTkLabel(
            info_text_frame,
            text=etablissement_text,
            font=("Arial", 11),
            text_color=etab_color,
            anchor="w"
        )
        etablissement_label.pack(anchor="w", pady=(2, 0))
        
        # Right side - Actions
        actions_frame = customtkinter.CTkFrame(
            card_content,
            fg_color="transparent"
        )
        actions_frame.pack(side="right", fill="y")
        
        # Action buttons
        edit_button = customtkinter.CTkButton(
            actions_frame,
            text="✏️ Modifier",
            font=("Arial", 11),
            width=80,
            height=32,
            corner_radius=8,
            fg_color=("orange", "darkorange"),
            hover_color=("darkorange", "orange"),
            command=lambda a=admin: self.toggle_edit_form(a)
        )
        edit_button.pack(side="left", padx=(0, 5))
        
        delete_button = customtkinter.CTkButton(
            actions_frame,
            text="🗑️ Supprimer",
            font=("Arial", 11),
            width=90,
            height=32,
            corner_radius=8,
            fg_color=("red", "darkred"),
            hover_color=("darkred", "red"),
            command=lambda a=admin: self.delete_admin(a)
        )
        delete_button.pack(side="left")
        
        # Store card reference
        admin['card_widget'] = card
    
    def toggle_edit_form(self, admin):
        """Toggle edit form for specific admin"""
        admin_id = admin['id_admin']
        
        # Close other edit forms
        for aid, form in list(self.edit_forms.items()):
            if aid != admin_id:
                try:
                    form.destroy()
                    del self.edit_forms[aid]
                except:
                    pass
        
        # Toggle current form
        if admin_id in self.edit_forms:
            try:
                self.edit_forms[admin_id].destroy()
                del self.edit_forms[admin_id]
            except:
                pass
        else:
            self.create_edit_form(admin)
    
    def create_edit_form(self, admin):
        """Create edit form for specific admin with etablissement selection"""
        admin_id = admin['id_admin']
        
        # Find the card widget
        card = admin.get('card_widget')
        if not card:
            return
        
        # Create edit form
        edit_form = customtkinter.CTkFrame(
            card,
            fg_color=("lightgray", "gray25"),
            corner_radius=12
        )
        edit_form.pack(fill="x", padx=10, pady=(5, 10))
        
        # Store reference
        self.edit_forms[admin_id] = edit_form
        
        # Form content
        form_content = customtkinter.CTkFrame(
            edit_form,
            fg_color="transparent"
        )
        form_content.pack(fill="x", padx=15, pady=15)
        
        # Configure grid - now 4 columns
        form_content.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        # Username field
        username_label = customtkinter.CTkLabel(
            form_content,
            text="Nom d'utilisateur:",
            font=("Arial", 10, "bold"),
            text_color=("black", "white")
        )
        username_label.grid(row=0, column=0, sticky="w", pady=(0, 5))
        
        username_entry = customtkinter.CTkEntry(
            form_content,
            font=("Arial", 11),
            height=30,
            corner_radius=6
        )
        username_entry.insert(0, admin['username'])
        username_entry.grid(row=1, column=0, sticky="ew", padx=(0, 8))
        
        # Password field
        password_label = customtkinter.CTkLabel(
            form_content,
            text="Nouveau mot de passe:",
            font=("Arial", 10, "bold"),
            text_color=("black", "white")
        )
        password_label.grid(row=0, column=1, sticky="w", pady=(0, 5))
        
        password_entry = customtkinter.CTkEntry(
            form_content,
            placeholder_text="Laisser vide = inchangé",
            font=("Arial", 11),
            height=30,
            corner_radius=6,
            show="*"
        )
        password_entry.grid(row=1, column=1, sticky="ew", padx=(4, 8))
        
        # Role field
        role_label = customtkinter.CTkLabel(
            form_content,
            text="Rôle:",
            font=("Arial", 10, "bold"),
            text_color=("black", "white")
        )
        role_label.grid(row=0, column=2, sticky="w", pady=(0, 5))
        
        role_menu = customtkinter.CTkOptionMenu(
            form_content,
            values=["admin", "root", "super"],
            font=("Arial", 11),
            height=30,
            corner_radius=6
        )
        role_menu.set(admin['role'])
        role_menu.grid(row=1, column=2, sticky="ew", padx=(4, 8))
        
        # Etablissement field
        etablissement_label = customtkinter.CTkLabel(
            form_content,
            text="Établissement:",
            font=("Arial", 10, "bold"),
            text_color=("black", "white")
        )
        etablissement_label.grid(row=0, column=3, sticky="w", pady=(0, 5))
        
        # Prepare etablissement options based on current role
        etablissement_options = self.get_etablissements_for_role(admin['role'])
        
        etablissement_menu = customtkinter.CTkOptionMenu(
            form_content,
            values=etablissement_options,
            font=("Arial", 11),
            height=30,
            corner_radius=6
        )
        
        # Set current etablissement
        if admin['role'] == 'super':
            etablissement_menu.set("TOUS LES ETABLISSEMENTS")
        elif admin.get('nom_etablissement') and admin['nom_etablissement'] in etablissement_options:
            etablissement_menu.set(admin['nom_etablissement'])
        elif etablissement_options and not etablissement_options[0].startswith("❌"):
            etablissement_menu.set(etablissement_options[0])
        
        etablissement_menu.grid(row=1, column=3, sticky="ew", padx=(4, 0))
        
        # Callback pour role change
        role_menu.configure(command=lambda role: self.on_role_change_edit(admin_id, role, etablissement_menu))
        
        # Buttons
        buttons_frame = customtkinter.CTkFrame(
            form_content,
            fg_color="transparent"
        )
        buttons_frame.grid(row=2, column=0, columnspan=4, pady=(15, 0))
        
        save_button = customtkinter.CTkButton(
            buttons_frame,
            text="💾 Enregistrer",
            font=("Arial", 10, "bold"),
            width=100,
            height=28,
            corner_radius=6,
            fg_color=("green", "darkgreen"),
            hover_color=("darkgreen", "green"),
            command=lambda: self.save_admin_changes(
                admin_id, username_entry.get(), password_entry.get(), 
                role_menu.get(), etablissement_menu.get()
            )
        )
        save_button.pack(side="left", padx=(0, 8))
        
        cancel_button = customtkinter.CTkButton(
            buttons_frame,
            text="❌ Annuler",
            font=("Arial", 10, "bold"),
            width=80,
            height=28,
            corner_radius=6,
            fg_color=("gray", "gray"),
            hover_color=("darkgray", "lightgray"),
            command=lambda: self.toggle_edit_form(admin)
        )
        cancel_button.pack(side="left")
    
    def on_role_change_edit(self, admin_id, selected_role, etablissement_menu):
        """Callback when role changes in edit form"""
        new_options = self.get_etablissements_for_role(selected_role)
        etablissement_menu.configure(values=new_options)
        if new_options and not new_options[0].startswith("❌"):
            if selected_role == "super":
                etablissement_menu.set("TOUS LES ETABLISSEMENTS")
            else:
                etablissement_menu.set(new_options[0])
    
    def get_etablissement_id_by_name(self, etablissement_name):
        """Get etablissement ID by name"""
        if etablissement_name.startswith("❌") or etablissement_name == "TOUS LES ETABLISSEMENTS":
            return None
            
        for etab in self.etablissements_data:
            if etab['nom_etablissement'] == etablissement_name:
                return etab['id_etablissement']
        return None
    
    def toggle_add_form(self):
        """Toggle add admin form visibility"""
        if self.add_form_frame.winfo_viewable():
            self.add_form_frame.pack_forget()
            self.add_button.configure(text="➕ Ajouter un Administrateur")
        else:
            # Recharger les établissements avant d'afficher le formulaire
            self.load_etablissements_data()
            self.add_form_frame.pack(fill="x", pady=(0, 20))
            self.add_button.configure(text="➖ Masquer le Formulaire")
            # Clear form
            self.add_username_entry.delete(0, 'end')
            self.add_password_entry.delete(0, 'end')
            self.add_role_menu.set("admin")
            # Reset etablissement options
            new_options = self.get_etablissements_for_role("admin")
            self.add_etablissement_menu.configure(values=new_options)
            if new_options and not new_options[0].startswith("❌"):
                self.add_etablissement_menu.set(new_options[0])
    
    def check_role_conflicts(self, role, etablissement_name, etablissement_id, exclude_admin_id=None):
        """Check for role conflicts in the same establishment"""
        if role != "root":
            return True, ""
            
        try:
            conn = connect_db()
            cursor = conn.cursor()
            
            # Check if a root admin already exists for this establishment
            if exclude_admin_id:
                cursor.execute("""
                    SELECT username FROM admin 
                    WHERE role = 'root' AND id_etablissement = %s AND id_admin != %s
                """, (etablissement_id, exclude_admin_id))
            else:
                cursor.execute("""
                    SELECT username FROM admin 
                    WHERE role = 'root' AND id_etablissement = %s
                """, (etablissement_id,))
            
            existing_root = cursor.fetchone()
            
            if existing_root:
                return False, f"Un administrateur ROOT existe déjà pour '{etablissement_name}': {existing_root[0]}"
                
            return True, ""
            
        except Exception as e:
            print(f"❌ Erreur vérification conflit: {e}")
            return False, f"Erreur de vérification: {str(e)}"
        finally:
            if conn:
                conn.close()
    
    def add_admin(self):
        """Add new admin with validation and etablissement link"""
        username = self.add_username_entry.get().strip()
        password = self.add_password_entry.get().strip()
        role = self.add_role_menu.get()
        etablissement_name = self.add_etablissement_menu.get()
        
        # Validation
        if not username:
            messagebox.showerror("Erreur", "Le nom d'utilisateur est requis.")
            return
        
        if not password:
            messagebox.showerror("Erreur", "Le mot de passe est requis.")
            return
        
        if len(password) < 4:
            messagebox.showerror("Erreur", "Le mot de passe doit contenir au moins 4 caractères.")
            return
        
        # Handle super admin special case
        etablissement_id = None
        if role == "super":
            # Super admin n'a pas d'établissement spécifique
            etablissement_id = None
        else:
            # Get etablissement ID
            etablissement_id = self.get_etablissement_id_by_name(etablissement_name)
            if not etablissement_id:
                messagebox.showerror("Erreur", f"Établissement sélectionné invalide: {etablissement_name}")
                return
            
            # Check for role conflicts
            can_create, conflict_message = self.check_role_conflicts(role, etablissement_name, etablissement_id)
            if not can_create:
                messagebox.showerror("Conflit de Rôle", conflict_message)
                return
        
        try:
            conn = connect_db()
            cursor = conn.cursor()
            
            # Check if username exists
            cursor.execute("SELECT * FROM admin WHERE username = %s", (username,))
            if cursor.fetchone():
                messagebox.showerror("Erreur", "Ce nom d'utilisateur existe déjà.")
                return
            
            # Hash password and insert with etablissement
            hashed_pw = hash_password(password)
            cursor.execute(
                "INSERT INTO admin (username, password, role, id_etablissement) VALUES (%s, %s, %s, %s)",
                (username, hashed_pw, role, etablissement_id)
            )
            conn.commit()
            
            # Success message based on role
            if role == "super":
                success_msg = f"✅ Super Administrateur '{username}' ajouté avec succès!\n🌐 Accès à tous les établissements"
            else:
                success_msg = f"✅ {role.upper()} '{username}' ajouté avec succès!\n🏛️ Établissement: {etablissement_name}"
            
            messagebox.showinfo("Succès", success_msg)
            
            # Hide form and reload data
            self.toggle_add_form()
            self.load_admins_data()
            
        except Exception as e:
            messagebox.showerror("Erreur", f"❌ Erreur lors de l'ajout: {str(e)}")
        finally:
            if conn:
                conn.close()
    
    def save_admin_changes(self, admin_id, new_username, new_password, new_role, new_etablissement_name):
        """Save admin changes including etablissement"""
        if not new_username.strip():
            messagebox.showerror("Erreur", "Le nom d'utilisateur est requis.")
            return
        
        # Handle super admin special case
        new_etablissement_id = None
        if new_role == "super":
            # Super admin n'a pas d'établissement spécifique
            new_etablissement_id = None
        else:
            # Get etablissement ID
            new_etablissement_id = self.get_etablissement_id_by_name(new_etablissement_name)
            if not new_etablissement_id:
                messagebox.showerror("Erreur", f"Établissement sélectionné invalide: {new_etablissement_name}")
                return
            
            # Check for role conflicts (excluding current admin)
            can_update, conflict_message = self.check_role_conflicts(
                new_role, new_etablissement_name, new_etablissement_id, admin_id
            )
            if not can_update:
                messagebox.showerror("Conflit de Rôle", conflict_message)
                return
        
        try:
            conn = connect_db()
            cursor = conn.cursor()
            
            # Check username conflict (except current admin)
            cursor.execute(
                "SELECT * FROM admin WHERE username = %s AND id_admin != %s",
                (new_username, admin_id)
            )
            if cursor.fetchone():
                messagebox.showerror("Erreur", "Ce nom d'utilisateur est déjà utilisé.")
                return
            
            # Update admin with etablissement
            if new_password.strip():
                hashed_pw = hash_password(new_password)
                cursor.execute(
                    "UPDATE admin SET username = %s, password = %s, role = %s, id_etablissement = %s WHERE id_admin = %s",
                    (new_username, hashed_pw, new_role, new_etablissement_id, admin_id)
                )
            else:
                cursor.execute(
                    "UPDATE admin SET username = %s, role = %s, id_etablissement = %s WHERE id_admin = %s",
                    (new_username, new_role, new_etablissement_id, admin_id)
                )
            
            conn.commit()
            
            # Success message based on role
            if new_role == "super":
                success_msg = f"✅ Super Administrateur '{new_username}' modifié avec succès!\n🌐 Accès global"
            else:
                success_msg = f"✅ {new_role.upper()} '{new_username}' modifié avec succès!\n🏛️ Établissement: {new_etablissement_name}"
            
            messagebox.showinfo("Succès", success_msg)
            
            # Close edit form and reload
            if admin_id in self.edit_forms:
                try:
                    self.edit_forms[admin_id].destroy()
                    del self.edit_forms[admin_id]
                except:
                    pass
            
            self.load_admins_data()
            
        except Exception as e:
            messagebox.showerror("Erreur", f"❌ Erreur lors de la modification: {str(e)}")
        finally:
            if conn:
                conn.close()
    
    def delete_admin(self, admin):
        """Delete admin with safety checks"""
        admin_id = admin['id_admin']
        
        try:
            conn = connect_db()
            cursor = conn.cursor()
            
            # Safety checks
            cursor.execute("SELECT COUNT(*) FROM admin")
            total_admins = cursor.fetchone()[0]
            
            if total_admins <= 1:
                messagebox.showwarning("Refusé", "Vous ne pouvez pas supprimer le dernier administrateur.")
                return
            
            # Check if trying to delete self - correction de l'accès aux données admin_actuel
            current_admin_id = self.admin_actuel.get("id") if isinstance(self.admin_actuel, dict) else None
            if admin_id == current_admin_id:
                messagebox.showwarning("Refusé", "Vous ne pouvez pas vous supprimer vous-même.")
                return
            
            # Check super admin deletion
            if admin['role'] == "super":
                cursor.execute("SELECT COUNT(*) FROM admin WHERE role = 'super'")
                super_count = cursor.fetchone()[0]
                
                if super_count <= 1:
                    messagebox.showwarning("Refusé", "Vous ne pouvez pas supprimer le dernier super administrateur.")
                    return
                
                # Extra confirmation for super admin
                if not messagebox.askyesno(
                    "⚠️ Confirmation Super Admin",
                    f"Vous êtes sur le point de supprimer le super admin '{admin['username']}'.\n"
                    f"🌐 Accès: GLOBAL\n\n"
                    f"Êtes-vous absolument sûr ?",
                    icon="warning"
                ):
                    return
            elif admin['role'] == "root":
                # Extra confirmation for root admin
                etab_name = admin.get('nom_etablissement', 'Établissement inconnu')
                if not messagebox.askyesno(
                    "⚠️ Confirmation ROOT Admin",
                    f"Vous êtes sur le point de supprimer l'admin ROOT '{admin['username']}'.\n"
                    f"🏛️ Établissement: {etab_name}\n\n"
                    f"Cet admin a les pleins pouvoirs sur cet établissement.\n"
                    f"Êtes-vous sûr de vouloir continuer ?",
                    icon="warning"
                ):
                    return
            else:
                # Regular confirmation  
                etab_name = admin.get('nom_etablissement', 'Aucun')
                if not messagebox.askyesno(
                    "❓ Confirmation",
                    f"Êtes-vous sûr de vouloir supprimer l'administrateur '{admin['username']}'?\n"
                    f"🏛️ Établissement: {etab_name}",
                    icon="question"
                ):
                    return
            
            # Delete admin
            cursor.execute("DELETE FROM admin WHERE id_admin = %s", (admin_id,))
            conn.commit()
            
            messagebox.showinfo("Succès", f"✅ Administrateur '{admin['username']}' supprimé avec succès!")
            self.load_admins_data()
            
        except Exception as e:
            messagebox.showerror("Erreur", f"❌ Erreur lors de la suppression: {str(e)}")
        finally:
            if conn:
                conn.close()
    
    def show_error(self, error_message):
        """Show error message in UI"""
        self.loading_frame.pack_forget()
        
        error_frame = customtkinter.CTkFrame(
            self.list_frame,
            fg_color="transparent"
        )
        error_frame.pack(fill="both", expand=True, pady=20)
        
        error_label = customtkinter.CTkLabel(
            error_frame,
            text=f"❌ {error_message}",
            font=("Arial", 14),
            text_color=("red", "red")
        )
        error_label.pack(expand=True)
        
        retry_button = customtkinter.CTkButton(
            error_frame,
            text="🔄 Réessayer",
            font=("Arial", 12),
            corner_radius=8,
            fg_color=("blue", "blue"),
            command=self.load_admins_data
        )
        retry_button.pack(pady=(10, 0))

# --- Main function for compatibility ---
def afficher_admins(content_area, admin_actuel):
    """Launch the modern admins manager"""
    admins_manager = ModernAdminsManager(content_area, admin_actuel)

# For testing
if __name__ == "__main__":
    import customtkinter
    
    # Test setup
    customtkinter.set_appearance_mode("dark")
    customtkinter.set_default_color_theme("blue")
    
    root = customtkinter.CTk()
    root.geometry("1200x800")
    root.title("👨‍💼 Gestion des Administrateurs")
    
    content = customtkinter.CTkScrollableFrame(root)
    content.pack(fill="both", expand=True, padx=20, pady=20)
    
    test_admin = {"id": 1, "username": "test_admin", "role": "super"}
    
    afficher_admins(content, test_admin)
    root.mainloop()