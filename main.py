from gui.login import afficher_login

if __name__ == "__main__":
    afficher_login()


def fix_widget_error(self):
    """Solution rapide pour l'erreur de widget"""
    try:
        # Forcer la mise à jour de l'interface
        self.root.update_idletasks()
        
        # Recréer le frame des candidats
        if hasattr(self, 'candidats_frame'):
            self.candidats_frame.destroy()
            self.creer_frame_candidats()
        
        # Recharger les données
        self.charger_candidats()
        
    except Exception as e:
        print(f"Erreur correction: {e}")
        # En dernier recours, redémarrer l'interface
        self.redemarrer_interface()