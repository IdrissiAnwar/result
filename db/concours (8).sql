-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Hôte : 127.0.0.1
-- Généré le : sam. 02 août 2025 à 11:48
-- Version du serveur : 10.4.32-MariaDB
-- Version de PHP : 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de données : `concours`
--

-- --------------------------------------------------------

--
-- Structure de la table `admin`
--

CREATE TABLE `admin` (
  `id_admin` int(11) NOT NULL,
  `root` tinyint(1) DEFAULT NULL,
  `username` varchar(100) NOT NULL,
  `password` varchar(255) NOT NULL COMMENT 'Stocker uniquement des mots de passe hachés (ex: bcrypt)',
  `role` varchar(20) DEFAULT 'super',
  `id_etablissement` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Déchargement des données de la table `admin`
--

INSERT INTO `admin` (`id_admin`, `root`, `username`, `password`, `role`, `id_etablissement`) VALUES
(0, NULL, 'anwar', '$2b$12$wNx8WvROEA8qJqpyaDJ.Du3Mxye86Xk26yWmSRbNi3Zwm7sZL.EJS', 'admin', NULL),
(1, 1, 'faraj', '$2b$12$6iXjQJiL/qnd5b8WFoOHeeIO003TU6jA6/9dYnbxKECh3XFZ8VDK6', 'super', NULL);

-- --------------------------------------------------------

--
-- Structure de la table `affectation`
--

CREATE TABLE `affectation` (
  `id_candi` int(10) UNSIGNED NOT NULL,
  `id_salle` int(10) UNSIGNED NOT NULL,
  `id_concours` int(10) UNSIGNED NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Structure de la table `candidat`
--

CREATE TABLE `candidat` (
  `id_candi` int(10) UNSIGNED NOT NULL,
  `username` varchar(100) NOT NULL,
  `N° Tel` varchar(20) DEFAULT NULL,
  `categorie` varchar(50) DEFAULT NULL,
  `cin` varchar(20) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Déchargement des données de la table `candidat`
--

INSERT INTO `candidat` (`id_candi`, `username`, `N° Tel`, `categorie`, `cin`, `email`) VALUES
(1, 'EAZ', '0000000', 'ZEDE', 'FA', 'FAZEZ@gmail.com');

-- --------------------------------------------------------

--
-- Structure de la table `categorie`
--

CREATE TABLE `categorie` (
  `id_categorie` int(11) NOT NULL,
  `nom_categorie` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Déchargement des données de la table `categorie`
--

INSERT INTO `categorie` (`id_categorie`, `nom_categorie`) VALUES
(2, 'Administrateur'),
(3, 'Ingénieur'),
(1, 'Technicien');

-- --------------------------------------------------------

--
-- Structure de la table `concours`
--

CREATE TABLE `concours` (
  `id_concours` int(10) UNSIGNED NOT NULL,
  `titre` varchar(100) NOT NULL,
  `description` varchar(100) DEFAULT NULL,
  `type_concours` varchar(100) DEFAULT NULL,
  `nb_candidats` int(11) DEFAULT NULL,
  `local` varchar(300) DEFAULT NULL,
  `id_sous_categorie` int(11) DEFAULT NULL,
  `created_by` varchar(100) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_by` varchar(100) DEFAULT NULL,
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  `id_etablissement` int(11) DEFAULT NULL,
  `date_ecrit` date DEFAULT NULL,
  `date_oral` date DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Déchargement des données de la table `concours`
--

INSERT INTO `concours` (`id_concours`, `titre`, `description`, `type_concours`, `nb_candidats`, `local`, `id_sous_categorie`, `created_by`, `created_at`, `updated_by`, `updated_at`, `id_etablissement`, `date_ecrit`, `date_oral`) VALUES
(3, 'Cadre de gestion et d\'encadrement A', '- Droit constitutionnel-Droits de l’Homme-Politiques publiques-Sciences Sociales-\n- Droit constituti', 'Écrit', 1000, 'FSR', 1, 'PC', '2025-07-09 11:39:06', NULL, '2025-07-09 11:39:06', 8, '2025-09-22', NULL),
(4, 'Recrutement administrateur 3ème grade', 'Nom du poste : Recrutement administrateur 3ème grade\nNombre de postes : 2\nType de recrutement : Recr', 'Écrit', 1000, 'Faculté Des Sciences Juridiques, Economiques Et Sociales - Agdal', 3, 'faraj', '2025-07-10 10:28:31', NULL, '2025-07-10 10:28:31', 6, '2025-09-09', NULL);

-- --------------------------------------------------------

--
-- Structure de la table `concours_candidat`
--

CREATE TABLE `concours_candidat` (
  `id_candi` int(10) UNSIGNED NOT NULL,
  `id_concours` int(10) UNSIGNED NOT NULL,
  `date_inscription` date DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Structure de la table `concours_salles`
--

CREATE TABLE `concours_salles` (
  `id_concours` int(10) UNSIGNED NOT NULL,
  `id_salle` int(10) UNSIGNED NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Structure de la table `etablissements`
--

CREATE TABLE `etablissements` (
  `id_etablissement` int(11) NOT NULL,
  `nom_etablissement` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Déchargement des données de la table `etablissements`
--

INSERT INTO `etablissements` (`id_etablissement`, `nom_etablissement`) VALUES
(1, 'Faculté Des Sciences De L\'éducation\r\n'),
(2, 'Faculté De Médecine Dentaire\r\n'),
(3, 'Faculté De Médecine Et De Pharmacie\r\n'),
(4, 'Faculté Des Sciences Juridiques, Economiques Et Sociales - Souissi\r\n'),
(5, 'Faculté Des Sciences Juridiques, Economiques Et Sociales De Salé\r\n'),
(6, 'Faculté Des Sciences Juridiques, Economiques Et Sociales - Agdal\r\n'),
(7, 'Ecole Normale Supérieure De l’Enseignement Technique\r\n'),
(8, 'Faculté Des Sciences De Rabat\r\n'),
(9, 'Ecole Nationale Supérieure d’Informatique Et d’Analyse Des Systèmes\r\n'),
(10, 'Ecole Normale Supérieure De Rabat\r\n'),
(11, 'Ecole Supérieure De Technologie De Salé\r\n'),
(12, 'Faculté Des Lettres Et Des Sciences Humaines De Rabat\r\n');

-- --------------------------------------------------------

--
-- Structure de la table `salle`
--

CREATE TABLE `salle` (
  `id_salle` int(10) UNSIGNED NOT NULL,
  `nom_salle` varchar(100) NOT NULL,
  `capacite` int(10) UNSIGNED NOT NULL,
  `adresse` varchar(255) DEFAULT NULL,
  `id_sous_categorie` int(11) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Structure de la table `sessions_admin`
--

CREATE TABLE `sessions_admin` (
  `id_session` int(11) NOT NULL,
  `id_admin` int(11) DEFAULT NULL,
  `nom_admin` varchar(255) DEFAULT NULL,
  `username` varchar(255) DEFAULT NULL,
  `role` varchar(50) DEFAULT NULL,
  `date_connexion` datetime DEFAULT NULL,
  `statut` varchar(20) DEFAULT 'actif'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Déchargement des données de la table `sessions_admin`
--

INSERT INTO `sessions_admin` (`id_session`, `id_admin`, `nom_admin`, `username`, `role`, `date_connexion`, `statut`) VALUES
(33, 1, 'faraj', 'faraj', 'super', '2025-07-14 14:12:40', 'actif'),
(34, 1, 'faraj', 'faraj', 'super', '2025-07-15 12:20:20', 'actif'),
(35, 1, 'faraj', 'faraj', 'super', '2025-07-15 13:13:49', 'actif'),
(36, 1, 'faraj', 'faraj', 'super', '2025-07-15 13:30:59', 'actif'),
(37, 1, 'faraj', 'faraj', 'super', '2025-07-15 13:34:31', 'actif'),
(38, 1, 'faraj', 'faraj', 'super', '2025-07-15 13:41:33', 'actif'),
(39, 1, 'faraj', 'faraj', 'super', '2025-07-15 13:49:45', 'actif'),
(40, 1, 'faraj', 'faraj', 'super', '2025-07-15 13:59:33', 'actif'),
(41, 1, 'faraj', 'faraj', 'super', '2025-07-15 14:04:43', 'actif'),
(42, 1, 'faraj', 'faraj', 'super', '2025-07-15 14:08:34', 'actif'),
(43, 1, 'faraj', 'faraj', 'super', '2025-07-15 14:11:48', 'actif'),
(44, 1, 'faraj', 'faraj', 'super', '2025-07-16 15:25:32', 'actif'),
(45, 1, 'faraj', 'faraj', 'super', '2025-07-17 15:12:34', 'actif'),
(46, 1, 'faraj', 'faraj', 'super', '2025-07-21 10:56:24', 'actif'),
(47, 1, 'faraj', 'faraj', 'super', '2025-07-21 11:03:36', 'actif'),
(48, 1, 'faraj', 'faraj', 'super', '2025-07-21 11:07:00', 'actif'),
(49, 1, 'faraj', 'faraj', 'super', '2025-07-21 11:11:53', 'actif'),
(50, 1, 'faraj', 'faraj', 'super', '2025-07-21 11:42:51', 'actif'),
(51, 1, 'faraj', 'faraj', 'super', '2025-07-21 13:08:35', 'actif'),
(52, 1, 'faraj', 'faraj', 'super', '2025-07-21 13:29:20', 'actif'),
(53, 1, 'faraj', 'faraj', 'super', '2025-07-21 13:32:53', 'actif'),
(54, 1, 'faraj', 'faraj', 'super', '2025-07-21 13:38:02', 'actif'),
(55, 1, 'faraj', 'faraj', 'super', '2025-07-21 13:42:28', 'actif'),
(56, 1, 'faraj', 'faraj', 'super', '2025-07-21 13:46:44', 'actif'),
(57, 1, 'faraj', 'faraj', 'super', '2025-07-21 13:57:36', 'actif');

-- --------------------------------------------------------

--
-- Structure de la table `sous_categorie`
--

CREATE TABLE `sous_categorie` (
  `id_sous_categorie` int(11) NOT NULL,
  `nom_sous_categorie` varchar(100) NOT NULL,
  `id_categorie` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Déchargement des données de la table `sous_categorie`
--

INSERT INTO `sous_categorie` (`id_sous_categorie`, `nom_sous_categorie`, `id_categorie`) VALUES
(1, 'Technicien 4e grade', 1),
(2, 'Technicien 3e grade', 1),
(3, '3e grade (Licence)', 2),
(4, '2e grade (Master)', 2),
(5, 'Ingénieur 1er grade', 3);

-- --------------------------------------------------------

--
-- Structure de la table `specialite`
--

CREATE TABLE `specialite` (
  `id_specialite` int(11) NOT NULL,
  `nom_specialite` varchar(100) NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `created_time` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Déchargement des données de la table `specialite`
--

INSERT INTO `specialite` (`id_specialite`, `nom_specialite`, `created_at`, `created_time`) VALUES
(1, 'Informatique', '2025-07-08 15:48:57', '2025-07-08 15:48:57'),
(2, 'Électronique', '2025-07-08 15:48:57', '2025-07-08 15:48:57'),
(3, 'Mécanique', '2025-07-08 15:48:57', '2025-07-08 15:48:57'),
(4, 'Génie Civil', '2025-07-08 15:48:57', '2025-07-08 15:48:57'),
(5, 'Comptabilité', '2025-07-08 15:48:57', '2025-07-08 15:48:57'),
(6, 'Ressources Humaines', '2025-07-08 15:48:57', '2025-07-08 15:48:57'),
(7, 'Marketing', '2025-07-08 15:48:57', '2025-07-08 15:48:57'),
(8, 'Gestion', '2025-07-08 15:48:57', '2025-07-08 15:48:57'),
(9, 'Mathématiques', '2025-07-08 15:48:57', '2025-07-08 15:48:57'),
(10, 'Physique', '2025-07-08 15:48:57', '2025-07-08 15:48:57'),
(11, 'Chimie', '2025-07-08 15:48:57', '2025-07-08 15:48:57'),
(12, 'Biologie', '2025-07-08 15:48:57', '2025-07-08 15:48:57'),
(13, 'Droit', '2025-07-08 15:48:57', '2025-07-08 15:48:57'),
(14, 'Économie', '2025-07-08 15:48:57', '2025-07-08 15:48:57');

--
-- Index pour les tables déchargées
--

--
-- Index pour la table `admin`
--
ALTER TABLE `admin`
  ADD PRIMARY KEY (`id_admin`),
  ADD KEY `fk_admin_etablissement` (`id_etablissement`);

--
-- Index pour la table `affectation`
--
ALTER TABLE `affectation`
  ADD PRIMARY KEY (`id_candi`,`id_concours`),
  ADD KEY `id_salle` (`id_salle`),
  ADD KEY `id_concours` (`id_concours`);

--
-- Index pour la table `candidat`
--
ALTER TABLE `candidat`
  ADD PRIMARY KEY (`id_candi`),
  ADD UNIQUE KEY `cin` (`cin`);

--
-- Index pour la table `categorie`
--
ALTER TABLE `categorie`
  ADD PRIMARY KEY (`id_categorie`),
  ADD UNIQUE KEY `nom_categorie` (`nom_categorie`);

--
-- Index pour la table `concours`
--
ALTER TABLE `concours`
  ADD PRIMARY KEY (`id_concours`),
  ADD KEY `id_etablissement` (`id_etablissement`);

--
-- Index pour la table `concours_candidat`
--
ALTER TABLE `concours_candidat`
  ADD PRIMARY KEY (`id_candi`,`id_concours`),
  ADD KEY `id_concours` (`id_concours`);

--
-- Index pour la table `concours_salles`
--
ALTER TABLE `concours_salles`
  ADD PRIMARY KEY (`id_concours`,`id_salle`),
  ADD KEY `id_salle` (`id_salle`);

--
-- Index pour la table `etablissements`
--
ALTER TABLE `etablissements`
  ADD PRIMARY KEY (`id_etablissement`);

--
-- Index pour la table `salle`
--
ALTER TABLE `salle`
  ADD PRIMARY KEY (`id_salle`),
  ADD KEY `id_sous_categorie` (`id_sous_categorie`);

--
-- Index pour la table `sessions_admin`
--
ALTER TABLE `sessions_admin`
  ADD PRIMARY KEY (`id_session`);

--
-- Index pour la table `sous_categorie`
--
ALTER TABLE `sous_categorie`
  ADD PRIMARY KEY (`id_sous_categorie`),
  ADD KEY `id_categorie` (`id_categorie`);

--
-- Index pour la table `specialite`
--
ALTER TABLE `specialite`
  ADD PRIMARY KEY (`id_specialite`),
  ADD UNIQUE KEY `nom_specialite` (`nom_specialite`);

--
-- AUTO_INCREMENT pour les tables déchargées
--

--
-- AUTO_INCREMENT pour la table `candidat`
--
ALTER TABLE `candidat`
  MODIFY `id_candi` int(10) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT pour la table `categorie`
--
ALTER TABLE `categorie`
  MODIFY `id_categorie` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT pour la table `concours`
--
ALTER TABLE `concours`
  MODIFY `id_concours` int(10) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT pour la table `etablissements`
--
ALTER TABLE `etablissements`
  MODIFY `id_etablissement` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=13;

--
-- AUTO_INCREMENT pour la table `salle`
--
ALTER TABLE `salle`
  MODIFY `id_salle` int(10) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT pour la table `sessions_admin`
--
ALTER TABLE `sessions_admin`
  MODIFY `id_session` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=58;

--
-- AUTO_INCREMENT pour la table `sous_categorie`
--
ALTER TABLE `sous_categorie`
  MODIFY `id_sous_categorie` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT pour la table `specialite`
--
ALTER TABLE `specialite`
  MODIFY `id_specialite` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=15;

--
-- Contraintes pour les tables déchargées
--

--
-- Contraintes pour la table `admin`
--
ALTER TABLE `admin`
  ADD CONSTRAINT `fk_admin_etablissement` FOREIGN KEY (`id_etablissement`) REFERENCES `etablissements` (`id_etablissement`);

--
-- Contraintes pour la table `affectation`
--
ALTER TABLE `affectation`
  ADD CONSTRAINT `affectation_ibfk_1` FOREIGN KEY (`id_candi`) REFERENCES `candidat` (`id_candi`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `affectation_ibfk_2` FOREIGN KEY (`id_salle`) REFERENCES `salle` (`id_salle`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `affectation_ibfk_3` FOREIGN KEY (`id_concours`) REFERENCES `concours` (`id_concours`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Contraintes pour la table `concours`
--
ALTER TABLE `concours`
  ADD CONSTRAINT `concours_ibfk_1` FOREIGN KEY (`id_etablissement`) REFERENCES `etablissements` (`id_etablissement`);

--
-- Contraintes pour la table `concours_candidat`
--
ALTER TABLE `concours_candidat`
  ADD CONSTRAINT `concours_candidat_ibfk_1` FOREIGN KEY (`id_candi`) REFERENCES `candidat` (`id_candi`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `concours_candidat_ibfk_2` FOREIGN KEY (`id_concours`) REFERENCES `concours` (`id_concours`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Contraintes pour la table `concours_salles`
--
ALTER TABLE `concours_salles`
  ADD CONSTRAINT `concours_salles_ibfk_1` FOREIGN KEY (`id_concours`) REFERENCES `concours` (`id_concours`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `concours_salles_ibfk_2` FOREIGN KEY (`id_salle`) REFERENCES `salle` (`id_salle`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Contraintes pour la table `salle`
--
ALTER TABLE `salle`
  ADD CONSTRAINT `salle_ibfk_1` FOREIGN KEY (`id_sous_categorie`) REFERENCES `sous_categorie` (`id_sous_categorie`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Contraintes pour la table `sous_categorie`
--
ALTER TABLE `sous_categorie`
  ADD CONSTRAINT `sous_categorie_ibfk_1` FOREIGN KEY (`id_categorie`) REFERENCES `categorie` (`id_categorie`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
