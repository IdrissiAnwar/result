import customtkinter
import mysql.connector
from tkinter import messagebox
import threading
import time
from datetime import datetime
from db.database import connect_db
from gui.admins import afficher_admins
from gui.affectation import afficher_affectation
from gui.candidats import afficher_candidats
from gui.concours import afficher_concours

# Set modern appearance (removed dark mode)
customtkinter.set_appearance_mode("light")
customtkinter.set_default_color_theme("blue")

class ModernDashboard:
    def __init__(self, admin_actuel):
        self.admin_actuel = admin_actuel
        self.current_view = "dashboard"
        self.setup_ui()
        self.load_dashboard_data()
    
    def setup_ui(self):
        """Initialize the modern dashboard UI"""
        self.app = customtkinter.CTk()
        self.app.title("Dashboard - Gestion des Concours")
        self.app.geometry("1400x800")
        self.app.minsize(1200, 700)
        self.center_window()
        self.create_sidebar()
        self.create_main_content()
        self.show_dashboard_view()
    
    def center_window(self):
        self.app.update_idletasks()
        width = 1400
        height = 800
        x = (self.app.winfo_screenwidth() // 2) - (width // 2)
        y = (self.app.winfo_screenheight() // 2) - (height // 2)
        self.app.geometry(f'{width}x{height}+{x}+{y}')
    
    #############################
    ##          SIDEBAR        ##
    #############################
    def create_sidebar(self):
        # Main sidebar container
        self.sidebar = customtkinter.CTkFrame(
            self.app,
            width=280,
            corner_radius=0,
            fg_color=("gray95", "gray20")
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # --- SIDEBAR CONTENT: use a scrollable frame for the upper part ---
        self.sidebar_scroll = customtkinter.CTkScrollableFrame(
            self.sidebar,
            fg_color="transparent",
            width=280
        )
        self.sidebar_scroll.pack(side="top", fill="both", expand=True)

        # All previous content (logo, user, nav) goes into sidebar_scroll
        self.create_sidebar_content(self.sidebar_scroll)

        # Footer always visible (logout button fixed at the bottom)
        self.create_sidebar_footer()
    
    def create_sidebar_content(self, parent):
        # Brand section
        brand_frame = customtkinter.CTkFrame(
            parent,
            height=100,
            fg_color="transparent"
        )
        brand_frame.pack(fill="x", pady=(20, 30), padx=20)
        
        logo_frame = customtkinter.CTkFrame(
            brand_frame,
            width=60,
            height=60,
            corner_radius=30,
            fg_color="blue"
        )
        logo_frame.pack(side="left")
        logo_label = customtkinter.CTkLabel(
            logo_frame,
            text="🎓",
            font=("Arial", 24),
            text_color="white"
        )
        logo_label.place(relx=0.5, rely=0.5, anchor="center")
        brand_text_frame = customtkinter.CTkFrame(
            brand_frame,
            fg_color="transparent"
        )
        brand_text_frame.pack(side="left", fill="both", expand=True, padx=(15, 0))
        brand_label = customtkinter.CTkLabel(
            brand_text_frame,
            text="Gestion Concours",
            font=("Arial", 16, "bold"),
            text_color="black",
            anchor="w"
        )
        brand_label.pack(anchor="w")
        version_label = customtkinter.CTkLabel(
            brand_text_frame,
            text="Version 2.0",
            font=("Arial", 10),
            text_color="gray50",
            anchor="w"
        )
        version_label.pack(anchor="w")
        
        # User info
        self.create_user_section_custom(parent)
        
        # Navigation menu
        self.create_navigation_menu_custom(parent)
    
    def create_user_section_custom(self, parent):
        user_frame = customtkinter.CTkFrame(
            parent,
            fg_color=("gray90", "gray25"),
            corner_radius=15
        )
        user_frame.pack(fill="x", pady=(0, 20), padx=20)
        avatar_frame = customtkinter.CTkFrame(
            user_frame,
            width=50,
            height=50,
            corner_radius=25,
            fg_color="green"
        )
        avatar_frame.pack(pady=(15, 10))
        avatar_label = customtkinter.CTkLabel(
            avatar_frame,
            text="👤",
            font=("Arial", 20),
            text_color="white"
        )
        avatar_label.place(relx=0.5, rely=0.5, anchor="center")
        username_label = customtkinter.CTkLabel(
            user_frame,
            text=self.admin_actuel.get('username', 'Admin'),
            font=("Arial", 14, "bold"),
            text_color="black"
        )
        username_label.pack()
        role_badge = customtkinter.CTkLabel(
            user_frame,
            text=f"🔑 {self.admin_actuel.get('role', 'user').upper()}",
            font=("Arial", 10),
            text_color="blue",
            fg_color="lightblue",
            corner_radius=10,
            width=80,
            height=20
        )
        role_badge.pack(pady=(5, 15))
    
    def create_navigation_menu_custom(self, parent):
        nav_frame = customtkinter.CTkFrame(
            parent,
            fg_color="transparent"
        )
        nav_frame.pack(fill="x", padx=20)
        menu_title = customtkinter.CTkLabel(
            nav_frame,
            text="NAVIGATION",
            font=("Arial", 12, "bold"),
            text_color="gray50",
            anchor="w"
        )
        menu_title.pack(fill="x", pady=(0, 10))
        menu_items = [
            ("🏠", "Dashboard", "dashboard"),
            ("👥", "Candidats", "candidats"),
            ("🎯", "Concours", "concours"),
            ("⚡", "Affectation", "affectation"),
        ]
        if self.admin_actuel.get("role") == "super":
            menu_items.insert(1, ("👨‍💼", "Admins", "admins"))
        self.nav_buttons = {}
        for icon, text, view_name in menu_items:
            button = customtkinter.CTkButton(
                nav_frame,
                text=f"{icon}  {text}",
                font=("Arial", 13),
                corner_radius=12,
                height=45,
                anchor="w",
                fg_color="transparent",
                text_color="gray60",
                hover_color="gray85",
                command=lambda v=view_name: self.switch_view(v)
            )
            button.pack(fill="x", pady=2)
            self.nav_buttons[view_name] = button
        self.highlight_active_button("dashboard")

    def create_sidebar_footer(self):
        footer_frame = customtkinter.CTkFrame(
            self.sidebar,
            fg_color="transparent"
        )
        footer_frame.pack(side="bottom", fill="x", padx=20, pady=20)
        logout_button = customtkinter.CTkButton(
            footer_frame,
            text="🚪  Déconnexion",
            font=("Arial", 12, "bold"),
            corner_radius=12,
            height=40,
            fg_color="red",
            text_color="white",
            hover_color="darkred",
            command=self.logout
        )
        logout_button.pack(fill="x")
    #############################
    ##    (SUITE CODE INCHANGÉ) ##
    #############################

    # ... tout le reste du code de ModernDashboard ne change pas ...
    # (create_main_content, create_header, update_time, etc.)
    # rien dans ta logique principale ou dans la création des vues à changer.

    # Copie-coller ici tout le reste de la classe ModernDashboard (inchangé)
    # ... sauf les fonctions de sidebar qui pointent désormais sur le scrollable frame ...

    # Pour économiser de la place ici, tout ton code est à garder à l'identique,
    # sauf les modifications listées ci-dessus pour la gestion de la sidebar.

    def create_main_content(self):
        """Create main content area"""
        self.main_content = customtkinter.CTkFrame(
            self.app,
            corner_radius=0,
            fg_color="gray98"
        )
        self.main_content.pack(side="right", fill="both", expand=True)
        self.create_header()
        self.content_area = customtkinter.CTkScrollableFrame(
            self.main_content,
            fg_color="transparent"
        )
        self.content_area.pack(fill="both", expand=True, padx=30, pady=(20, 30))
    
    def create_header(self):
        """Create modern header with breadcrumb and actions"""
        header_frame = customtkinter.CTkFrame(
            self.main_content,
            height=80,
            corner_radius=0,
            fg_color="white"
        )
        header_frame.pack(fill="x", padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Left side - Title and breadcrumb
        left_frame = customtkinter.CTkFrame(
            header_frame,
            fg_color="transparent"
        )
        left_frame.pack(side="left", fill="y", padx=30, pady=15)
        
        self.page_title = customtkinter.CTkLabel(
            left_frame,
            text="Dashboard",
            font=("Arial", 24, "bold"),
            text_color="black"
        )
        self.page_title.pack(anchor="w")
        
        self.breadcrumb = customtkinter.CTkLabel(
            left_frame,
            text="Accueil / Dashboard",
            font=("Arial", 12),
            text_color="gray50"
        )
        self.breadcrumb.pack(anchor="w")
        
        # Right side - Actions and time
        right_frame = customtkinter.CTkFrame(
            header_frame,
            fg_color="transparent"
        )
        right_frame.pack(side="right", fill="y", padx=30, pady=15)
        
        # Current time
        self.time_label = customtkinter.CTkLabel(
            right_frame,
            text="",
            font=("Arial", 12),
            text_color="gray50"
        )
        self.time_label.pack(anchor="e")
        
        # Update time
        self.update_time()
    
    def update_time(self):
        """Update current time display"""
        try:
            current_time = datetime.now().strftime("%d/%m/%Y - %H:%M:%S")
            self.time_label.configure(text=current_time)
            self.app.after(1000, self.update_time)
        except Exception as e:
            print(f"Erreur mise à jour heure: {e}")
    
    def highlight_active_button(self, active_view):
        """Highlight the active navigation button"""
        for view_name, button in self.nav_buttons.items():
            if view_name == active_view:
                button.configure(
                    fg_color="blue",
                    text_color="white"
                )
            else:
                button.configure(
                    fg_color="transparent",
                    text_color="gray60"
                )
    
    def switch_view(self, view_name):
        """Switch between different views"""
        try:
            self.current_view = view_name
            self.highlight_active_button(view_name)
            
            # Clear content area
            for widget in self.content_area.winfo_children():
                widget.destroy()
            
            # Update header
            view_titles = {
                "dashboard": ("Dashboard", "Accueil / Dashboard"),
                "candidats": ("Gestion des Candidats", "Accueil / Candidats"),
                "concours": ("Gestion des Concours", "Accueil / Concours"),
                "affectation": ("Affectation Automatique", "Accueil / Affectation"),
                "admins": ("Gestion des Admins", "Accueil / Admins")
            }
            
            title, breadcrumb = view_titles.get(view_name, ("Page", "Accueil / Page"))
            self.page_title.configure(text=title)
            self.breadcrumb.configure(text=breadcrumb)
            
            # Load view content
            if view_name == "dashboard":
                self.show_dashboard_view()
            elif view_name == "admins":
                if self.admin_actuel.get("role") == "super":
                    afficher_admins(self.content_area, self.admin_actuel)
                else:
                    self.show_access_denied()
            elif view_name == "candidats":
                afficher_candidats(self.content_area)
            elif view_name == "concours":
                afficher_concours(self.content_area)
            elif view_name == "affectation":
                afficher_affectation(self.content_area)
            else:
                self.show_placeholder_view(view_name)
                
        except Exception as e:
            print(f"Erreur changement de vue {view_name}: {e}")
            self.show_error_view(f"Erreur lors du chargement de {view_name}")
    
    def show_access_denied(self):
        """Show access denied message"""
        denied_frame = customtkinter.CTkFrame(
            self.content_area,
            fg_color="white",
            corner_radius=15
        )
        denied_frame.pack(fill="both", expand=True)
        
        # Icon
        icon_label = customtkinter.CTkLabel(
            denied_frame,
            text="🚫",
            font=("Arial", 48)
        )
        icon_label.pack(pady=(100, 20))
        
        # Title
        title_label = customtkinter.CTkLabel(
            denied_frame,
            text="Accès Refusé",
            font=("Arial", 24, "bold"),
            text_color="red"
        )
        title_label.pack()
        
        # Description
        desc_label = customtkinter.CTkLabel(
            denied_frame,
            text="Vous n'avez pas les permissions nécessaires pour accéder à cette section.",
            font=("Arial", 14),
            text_color="gray50"
        )
        desc_label.pack(pady=(10, 0))
    
    def show_error_view(self, error_message):
        """Show error view"""
        error_frame = customtkinter.CTkFrame(
            self.content_area,
            fg_color="white",
            corner_radius=15
        )
        error_frame.pack(fill="both", expand=True)
        
        # Icon
        icon_label = customtkinter.CTkLabel(
            error_frame,
            text="⚠️",
            font=("Arial", 48)
        )
        icon_label.pack(pady=(100, 20))
        
        # Title
        title_label = customtkinter.CTkLabel(
            error_frame,
            text="Erreur",
            font=("Arial", 24, "bold"),
            text_color="red"
        )
        title_label.pack()
        
        # Description
        desc_label = customtkinter.CTkLabel(
            error_frame,
            text=error_message,
            font=("Arial", 14),
            text_color="gray50"
        )
        desc_label.pack(pady=(10, 0))
    
    def show_dashboard_view(self):
        """Show modern dashboard with stats and widgets"""
        try:
            # Welcome section
            welcome_frame = customtkinter.CTkFrame(
                self.content_area,
                fg_color="white",
                corner_radius=15
            )
            welcome_frame.pack(fill="x", pady=(0, 20))
            
            welcome_content = customtkinter.CTkFrame(
                welcome_frame,
                fg_color="transparent"
            )
            welcome_content.pack(fill="x", padx=30, pady=25)
            
            welcome_title = customtkinter.CTkLabel(
                welcome_content,
                text=f"Bonjour, {self.admin_actuel.get('username', 'Admin')} ! 👋",
                font=("Arial", 20, "bold"),
                text_color="black"
            )
            welcome_title.pack(anchor="w")
            
            welcome_subtitle = customtkinter.CTkLabel(
                welcome_content,
                text="Voici un aperçu de votre système de gestion des concours",
                font=("Arial", 14),
                text_color="gray50"
            )
            welcome_subtitle.pack(anchor="w", pady=(5, 0))
            
            # Statistics cards
            self.create_stats_cards()
            
            # Recent activity section
            self.create_recent_activity()
            
            # Quick actions
            self.create_quick_actions()
            
        except Exception as e:
            print(f"Erreur affichage dashboard: {e}")
            self.show_error_view("Erreur lors du chargement du dashboard")
    
    def create_stats_cards(self):
        """Create modern statistics cards"""
        stats_frame = customtkinter.CTkFrame(
            self.content_area,
            fg_color="transparent"
        )
        stats_frame.pack(fill="x", pady=(0, 20))
        
        # Loading indicator
        loading_frame = customtkinter.CTkFrame(
            stats_frame,
            fg_color="white",
            corner_radius=15
        )
        loading_frame.pack(fill="x", pady=10)
        
        self.stats_loading = customtkinter.CTkLabel(
            loading_frame,
            text="📊 Chargement des statistiques...",
            font=("Arial", 14),
            text_color="gray50"
        )
        self.stats_loading.pack(pady=20)
        
        self.stats_cards_frame = stats_frame
    
    def load_dashboard_data(self):
        """Load dashboard data in background"""
        def load_data():
            try:
                time.sleep(0.5)  # Simulate loading
                
                # Get stats
                stats = {
                    "candidats": self.count_rows("candidat"),
                    "concours": self.count_rows("concours"),
                    "admins": self.count_rows("admin") if self.admin_actuel.get("role") == "super" else None
                }
                
                # Update UI on main thread
                self.app.after(0, self.display_stats_cards, stats)
                
            except Exception as e:
                print(f"Erreur chargement données: {e}")
                # Show error stats
                error_stats = {
                    "candidats": "Erreur",
                    "concours": "Erreur",
                    "admins": None
                }
                self.app.after(0, self.display_stats_cards, error_stats)
        
        threading.Thread(target=load_data, daemon=True).start()
    
    def display_stats_cards(self, stats):
        """Display statistics cards with animation"""
        try:
            # Remove loading indicator
            for widget in self.stats_cards_frame.winfo_children():
                widget.destroy()
            
            # Cards container
            cards_container = customtkinter.CTkFrame(
                self.stats_cards_frame,
                fg_color="transparent"
            )
            cards_container.pack(fill="x")
            
            # Configure grid
            if stats["admins"] is not None:
                cards_container.grid_columnconfigure((0, 1, 2, 3), weight=1)
            else:
                cards_container.grid_columnconfigure((0, 1, 2), weight=1)
            
            # Card data
            card_data = [
                ("👥", "Candidats", stats["candidats"], ("lightgreen", "darkgreen")),
                ("🎯", "Concours", stats["concours"], ("lightyellow", "orange")),
            ]
            
            # Add admin card for super users
            if stats["admins"] is not None:
                card_data.append(("👨‍💼", "Admins", stats["admins"], ("lightcoral", "darkred")))
            
            # Create cards
            for i, (icon, title, value, colors) in enumerate(card_data):
                self.create_stat_card(cards_container, icon, title, value, colors, i)
                
        except Exception as e:
            print(f"Erreur affichage cartes: {e}")
    
    def create_stat_card(self, parent, icon, title, value, colors, column):
        """Create individual statistic card"""
        try:
            card = customtkinter.CTkFrame(
                parent,
                fg_color="white",
                corner_radius=15,
                height=120
            )
            card.grid(row=0, column=column, padx=10, pady=10, sticky="ew")
            
            # Icon
            icon_frame = customtkinter.CTkFrame(
                card,
                width=50,
                height=50,
                corner_radius=25,
                fg_color=colors[0]
            )
            icon_frame.pack(pady=(20, 10))
            
            icon_label = customtkinter.CTkLabel(
                icon_frame,
                text=icon,
                font=("Arial", 20),
                text_color="white"
            )
            icon_label.place(relx=0.5, rely=0.5, anchor="center")
            
            # Value
            display_value = str(value) if value not in [None, "Erreur", "-"] else "N/A"
            value_label = customtkinter.CTkLabel(
                card,
                text=display_value,
                font=("Arial", 24, "bold"),
                text_color="black"
            )
            value_label.pack()
            
            # Title
            title_label = customtkinter.CTkLabel(
                card,
                text=title,
                font=("Arial", 12),
                text_color="gray50"
            )
            title_label.pack(pady=(0, 15))
            
        except Exception as e:
            print(f"Erreur création carte {title}: {e}")
    def get_recent_activities(self):
        """Récupérer les activités récentes depuis la base de données"""
        try:
            conn = connect_db()
            if not conn:
                return self.get_fallback_activities()
            
            cursor = conn.cursor(dictionary=True)
            activities = []
            
            # 2. Récupérer les derniers concours
            cursor.execute("""
                SELECT titre, created_at, date_ecrit, date_oral,
                    'concours' as type_activity
                FROM concours 
                WHERE created_at IS NOT NULL
                ORDER BY created_at DESC 
                LIMIT 3
            """)
            concours_list = cursor.fetchall()
            
            for concours in concours_list:
                time_diff = self.get_time_difference(concours['created_at'])
                
                message = f"Nouveau concours: {concours['titre']}"
                
                # Ajouter info sur les dates d'examen
                dates_info = []
                if concours['date_ecrit']:
                    dates_info.append(f"Écrit: {concours['date_ecrit'].strftime('%d/%m')}")
                if concours['date_oral']:
                    dates_info.append(f"Oral: {concours['date_oral'].strftime('%d/%m')}")
                
                if dates_info:
                    message += f" ({', '.join(dates_info)})"
                
                activities.append({
                    'icon': '🎯',
                    'message': message,
                    'time': time_diff,
                    'type': 'concours',
                    'raw_date': concours['created_at']
                })

            
            # Trier par date décroissante et limiter à 6 activités
            activities.sort(key=lambda x: x['raw_date'], reverse=True)
            return activities[:6]
            
        except mysql.connector.Error as db_error:
            print(f"Erreur base de données (activités): {db_error}")
            return self.get_fallback_activities()
        except Exception as e:
            print(f"Erreur récupération activités: {e}")
            return self.get_fallback_activities()
        finally:
            try:
                if 'conn' in locals() and conn:
                    conn.close()
            except:
                pass
    def get_time_difference(self, date_creation):
        """Calculer la différence de temps depuis la création"""
        try:
            # Gestion des différents types de dates
            if isinstance(date_creation, str):
                # Essayer différents formats de date
                for fmt in ["%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%d/%m/%Y %H:%M:%S"]:
                    try:
                        created_date = datetime.strptime(date_creation, fmt)
                        break
                    except ValueError:
                        continue
                else:
                    # Si aucun format ne marche
                    return {
                        'display': "Date invalide",
                        'raw_time': datetime.now()
                    }
            else:
                created_date = date_creation
                    
            now = datetime.now()
            diff = now - created_date
            
            # Calculer la différence lisible
            if diff.days > 7:
                weeks = diff.days // 7
                time_str = f"Il y a {weeks} semaine{'s' if weeks > 1 else ''}"
            elif diff.days > 0:
                if diff.days == 1:
                    time_str = "Hier"
                else:
                    time_str = f"Il y a {diff.days} jours"
            elif diff.seconds > 3600:
                hours = diff.seconds // 3600
                if hours == 1:
                    time_str = "Il y a 1 heure"
                else:
                    time_str = f"Il y a {hours}h"
            elif diff.seconds > 60:
                minutes = diff.seconds // 60
                if minutes == 1:
                    time_str = "Il y a 1 min"
                else:
                    time_str = f"Il y a {minutes} min"
            elif diff.seconds > 10:
                time_str = f"Il y a {diff.seconds}s"
            else:
                time_str = "À l'instant"
                    
            return {
                'display': time_str,
                'raw_time': created_date
            }
            
        except Exception as e:
            print(f"Erreur calcul temps: {e}")
            return {
                'display': "Date inconnue",
                'raw_time': datetime.now()
            }

    def get_fallback_activities(self):
        """Activités de secours en cas d'erreur de base de données"""
        current_time = datetime.now()
        return [
            {
                'icon': '🚀',
                'message': "Système de gestion des concours démarré",
                'time': {
                    'display': "À l'instant", 
                    'raw_time': current_time
                },
                'type': 'system',
                'raw_date': current_time
            },
            {
                'icon': '🔐',
                'message': f"Connexion de {self.admin_actuel.get('username', 'Admin')}",
                'time': {
                    'display': "Il y a quelques secondes", 
                    'raw_time': current_time
                },
                'type': 'login',
                'raw_date': current_time
            },
            {
                'icon': '🔧',
                'message': "Configuration du dashboard vérifiée",
                'time': {
                    'display': "Il y a 1 min", 
                    'raw_time': current_time
                },
                'type': 'system',
                'raw_date': current_time
            }
        ]
    def create_recent_activity(self):
        """Create recent activity section with real data"""
        try:
            activity_frame = customtkinter.CTkFrame(
                self.content_area,
                fg_color="white",
                corner_radius=15
            )
            activity_frame.pack(fill="x", pady=(0, 20))
            
            # Header avec bouton de rafraîchissement
            header_frame = customtkinter.CTkFrame(
                activity_frame,
                fg_color="transparent"
            )
            header_frame.pack(fill="x", padx=25, pady=(20, 10))
            
            activity_title = customtkinter.CTkLabel(
                header_frame,
                text="📈 Activité Récente",
                font=("Arial", 16, "bold"),
                text_color="black"
            )
            activity_title.pack(side="left")
            
            # Bouton de rafraîchissement
            refresh_button = customtkinter.CTkButton(
                header_frame,
                text="🔄",
                width=30,
                height=30,
                corner_radius=15,
                fg_color="blue",
                hover_color="darkblue",
                command=self.refresh_activities
            )
            refresh_button.pack(side="right")
            
            # Container pour les activités
            self.activities_container = customtkinter.CTkFrame(
                activity_frame,
                fg_color="transparent"
            )
            self.activities_container.pack(fill="x", padx=25, pady=(10, 20))
            
            # Charger les activités
            self.load_activities()
            
        except Exception as e:
            print(f"Erreur création activité récente: {e}")

    def load_activities(self):
        """Charger et afficher les activités récentes"""
        try:
            # Afficher un indicateur de chargement
            loading_label = customtkinter.CTkLabel(
                self.activities_container,
                text="⏳ Chargement des activités...",
                font=("Arial", 12),
                text_color="gray50"
            )
            loading_label.pack(pady=10)
            
            # Charger les activités en arrière-plan
            def load_activities_thread():
                activities = self.get_recent_activities()
                self.app.after(0, self.display_activities, activities)
            
            threading.Thread(target=load_activities_thread, daemon=True).start()
            
        except Exception as e:
            print(f"Erreur chargement activités: {e}")

    def display_activities(self, activities):
            """Afficher les activités dans l'interface"""
            try:
                # Nettoyer le container
                for widget in self.activities_container.winfo_children():
                    widget.destroy()
                
                # Afficher les activités ou un message si vide
                if not activities:
                    no_activity_label = customtkinter.CTkLabel(
                        self.activities_container,
                        text="🔇 Aucune activité récente",
                        font=("Arial", 12),
                        text_color="gray50"
                    )
                    no_activity_label.pack(pady=20)
                    return
                
                # Créer les éléments d'activité
                for activity in activities:
                    activity_item_frame = customtkinter.CTkFrame(
                        self.activities_container,
                        fg_color="gray95",
                        corner_radius=8,
                        height=40
                    )
                    activity_item_frame.pack(fill="x", pady=2)
                    
                    # Container horizontal
                    content_frame = customtkinter.CTkFrame(
                        activity_item_frame,
                        fg_color="transparent"
                    )
                    content_frame.pack(fill="both", expand=True, padx=15, pady=8)
                    
                    # Icône et message
                    message_frame = customtkinter.CTkFrame(
                        content_frame,
                        fg_color="transparent"
                    )
                    message_frame.pack(side="left", fill="both", expand=True)
                    
                    activity_text = customtkinter.CTkLabel(
                        message_frame,
                        text=f"{activity['icon']} {activity['message']}",
                        font=("Arial", 12),
                        text_color="black",
                        anchor="w"
                    )
                    activity_text.pack(side="left")
                    
                    # Timestamp
                    time_label = customtkinter.CTkLabel(
                        content_frame,
                        text=activity['time']['display'],
                        font=("Arial", 10),
                        text_color="gray50"
                    )
                    time_label.pack(side="right")
                
            except Exception as e:
                print(f"Erreur affichage activités: {e}")

    def refresh_activities(self):
            """Rafraîchir les activités récentes"""
            try:
                self.load_activities()
            except Exception as e:
                print(f"Erreur rafraîchissement activités: {e}")
            
    def create_quick_actions(self):
                """Create quick actions section"""
                try:
                    actions_frame = customtkinter.CTkFrame(
                        self.content_area,
                        fg_color="white",
                        corner_radius=15
                    )
                    actions_frame.pack(fill="x", pady=(0, 20))
                    
                    # Header
                    actions_title = customtkinter.CTkLabel(
                        actions_frame,
                        text="⚡ Actions Rapides",
                        font=("Arial", 16, "bold"),
                        text_color="black"
                    )
                    actions_title.pack(pady=(20, 15))
                    
                    # Buttons container
                    buttons_frame = customtkinter.CTkFrame(
                        actions_frame,
                        fg_color="transparent"
                    )
                    buttons_frame.pack(fill="x", padx=25, pady=(0, 20))
                    
                    # Quick action buttons
                    actions = [
                        ("➕ Nouveau Candidat", lambda: self.switch_view("candidats")),
                        ("🎯 Nouveau Concours", lambda: self.switch_view("concours")),
                        ("⚡ Lancer Affectation", lambda: self.switch_view("affectation"))
                    ]
                    
                    for i, (text, command) in enumerate(actions):
                        if i % 2 == 0:
                            row_frame = customtkinter.CTkFrame(buttons_frame, fg_color="transparent")
                            row_frame.pack(fill="x", pady=5)
                        
                        button = customtkinter.CTkButton(
                            row_frame,
                            text=text,
                            font=("Arial", 12),
                            corner_radius=12,
                            height=40,
                            fg_color="blue",
                            hover_color="darkblue",
                            command=command
                        )
                        button.pack(side="left", expand=True, fill="x", padx=(0, 10) if i % 2 == 0 else (10, 0))
                        
                except Exception as e:
                    print(f"Erreur actions rapides: {e}")
            
    def show_placeholder_view(self, view_name):

                """Show placeholder for unimplemented views"""
                try:
                    placeholder_frame = customtkinter.CTkFrame(
                        self.content_area,
                        fg_color="white",
                        corner_radius=15
                    )
                    placeholder_frame.pack(fill="both", expand=True)
                    
                    # Icon
                    icon_dict = {
                        "candidats": "👥",
                        "affectation": "⚡"
                    }
                    
                    icon_label = customtkinter.CTkLabel(
                        placeholder_frame,
                        text=icon_dict.get(view_name, "📄"),
                        font=("Arial", 48)
                    )
                    icon_label.pack(pady=(100, 20))
                    
                    # Title
                    title_label = customtkinter.CTkLabel(
                        placeholder_frame,
                        text=f"Module {view_name.capitalize()}",
                        font=("Arial", 24, "bold"),
                        text_color="black"
                    )
                    title_label.pack()
                    
                    # Description
                    desc_label = customtkinter.CTkLabel(
                        placeholder_frame,
                        text="Cette fonctionnalité sera bientôt disponible",
                        font=("Arial", 14),
                        text_color="gray50"
                    )
                    desc_label.pack(pady=(10, 0))
                    
                except Exception as e:
                    print(f"Erreur placeholder {view_name}: {e}")
            
    def count_rows(self, table_name):
                """Count rows in database table with error handling"""
                try:
                    conn = connect_db()
                    if not conn:
                        return "Erreur"
                        
                    cursor = conn.cursor()
                    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                    result = cursor.fetchone()
                    return result[0] if result else 0
                    
                except mysql.connector.Error as db_error:
                    print(f"Erreur base de données ({table_name}): {db_error}")
                    return "Erreur"
                except Exception as e:
                    print(f"Erreur générale ({table_name}): {e}")
                    return "Erreur"
                finally:
                    try:
                        if 'conn' in locals() and conn:
                            conn.close()
                    except:
                        pass
            
    def logout(self):
                """Handle logout with confirmation"""
                try:
                    result = messagebox.askyesno(
                        "Confirmation",
                        "Êtes-vous sûr de vouloir vous déconnecter ?",
                        icon="question"
                    )
                    if result:
                        self.app.destroy()
                except Exception as e:
                    print(f"Erreur déconnexion: {e}")
                    self.app.destroy()
            
    def run(self):
                """Start the dashboard application"""
                try:
                    self.app.mainloop()
                except Exception as e:
                    print(f"Erreur lancement application: {e}")

# --- Main function for compatibility ---
def afficher_dashboard(admin_actuel):
    """Launch the modern dashboard"""
    try:
        if not admin_actuel or not isinstance(admin_actuel, dict):
            print("Erreur: admin_actuel invalide")
            return
            
        dashboard = ModernDashboard(admin_actuel)
        dashboard.run()
    except Exception as e:
        print(f"Erreur lancement dashboard: {e}")

# For direct execution
if __name__ == "__main__":
    # Test data
    test_admin = {
        "id": 1,
        "username": "admin_test",
        "role": "super"
    }
    afficher_dashboard(test_admin)