-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Mar 11, 2026 at 07:27 AM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `lib_sys_db`
--

-- --------------------------------------------------------

--
-- Table structure for table `books`
--

CREATE TABLE `books` (
  `id` int(11) NOT NULL,
  `title` varchar(255) NOT NULL,
  `author` varchar(255) DEFAULT NULL,
  `shelf_mark_id` int(11) DEFAULT NULL,
  `genre_id` int(11) DEFAULT NULL,
  `quantity` int(11) DEFAULT 1,
  `status` enum('enabled','disabled') DEFAULT 'enabled',
  `is_archived` tinyint(1) NOT NULL DEFAULT 0,
  `archived_at` datetime DEFAULT NULL,
  `archived_by` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `books`
--

INSERT INTO `books` (`id`, `title`, `author`, `shelf_mark_id`, `genre_id`, `quantity`, `status`, `is_archived`, `archived_at`, `archived_by`) VALUES
(1, 'Introduction to Modern Physics', 'David Halliday', 4, 4, 5, 'enabled', 1, '2026-03-01 05:29:40', NULL),
(2, 'Fundamentals of Biology', 'Sylvia Mader', 4, 4, 4, 'enabled', 0, NULL, NULL),
(3, 'Computer Networks Explained', 'Andrew Tanenbaum', 5, 5, 3, 'enabled', 0, NULL, NULL),
(4, 'Database System Concepts', 'Abraham Silberschatz', 5, 5, 6, 'enabled', 0, NULL, NULL),
(5, 'Principles of Marketing', 'Philip Kotler', 6, 7, 3, 'enabled', 0, NULL, NULL),
(6, 'Business Strategy Casebook', 'John Thompson', 6, 7, 3, 'enabled', 0, NULL, NULL),
(7, 'The Psychology of Human Behavior', 'Robert Feldman', 1, 2, 5, 'enabled', 0, NULL, NULL),
(8, 'Social Science Research Methods', 'Alan Bryman', 2, 6, 4, 'enabled', 0, NULL, NULL),
(9, 'Writing the Literature Review', 'Lawrence Machi', 3, 14, 5, 'enabled', 0, NULL, NULL),
(10, 'Research Design and Literature Studies', 'John Creswell', 3, 14, 4, 'enabled', 0, NULL, NULL),
(11, 'Pride and Prejudice', 'Jane Austen', 14, 13, 4, 'enabled', 0, NULL, NULL),
(12, '1984', 'George Orwell', 14, 13, 7, 'enabled', 0, NULL, NULL),
(13, 'The Hobbit', 'J.R.R. Tolkien', 8, 9, 7, 'enabled', 0, NULL, NULL),
(14, 'Dune', 'Frank Herbert', 8, 9, 4, 'enabled', 0, NULL, NULL),
(15, 'Sherlock Holmes: The Complete Novels', 'Arthur Conan Doyle', 9, 10, 5, 'enabled', 0, NULL, NULL),
(16, 'The Da Vinci Code', 'Dan Brown', 10, 3, 6, 'enabled', 0, NULL, NULL),
(17, 'The Shining', 'Stephen King', 11, 1, 4, 'enabled', 0, NULL, NULL),
(18, 'The Notebook', 'Nicholas Sparks', 12, 12, 6, 'enabled', 0, NULL, NULL),
(19, 'The Book Thief', 'Markus Zusak', 13, 11, 5, 'enabled', 0, NULL, NULL),
(20, 'To Kill a Mockingbird', 'Harper Lee', 7, 8, 6, 'enabled', 0, NULL, NULL);

-- --------------------------------------------------------

--
-- Table structure for table `borrow_records`
--

CREATE TABLE `borrow_records` (
  `id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `book_id` int(11) NOT NULL,
  `borrow_date` timestamp NOT NULL DEFAULT current_timestamp(),
  `return_date` timestamp NULL DEFAULT NULL,
  `due_date` timestamp NULL DEFAULT NULL,
  `status` enum('borrow','returned','overdue') DEFAULT 'borrow',
  `is_archived` tinyint(1) NOT NULL DEFAULT 0,
  `archived_at` datetime DEFAULT NULL,
  `archived_by` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `borrow_records`
--

INSERT INTO `borrow_records` (`id`, `user_id`, `book_id`, `borrow_date`, `return_date`, `due_date`, `status`, `is_archived`, `archived_at`, `archived_by`) VALUES
(1, 12, 5, '2026-02-28 16:00:00', NULL, '2026-03-14 16:00:00', '', 0, NULL, NULL),
(2, 12, 2, '2026-02-28 16:00:00', '2026-02-28 16:00:00', '2026-03-14 16:00:00', 'returned', 1, '2026-03-01 05:29:58', NULL),
(3, 17, 13, '2026-02-28 16:00:00', '2026-02-28 16:00:00', '2026-03-14 16:00:00', 'returned', 0, NULL, NULL),
(4, 13, 11, '2026-02-28 16:00:00', NULL, '2026-03-14 16:00:00', '', 0, NULL, NULL),
(5, 15, 8, '2026-02-28 16:00:00', '2026-02-28 16:00:00', '2026-03-14 16:00:00', 'returned', 0, NULL, NULL),
(6, 14, 11, '2026-02-28 16:00:00', NULL, '2026-03-14 16:00:00', '', 0, NULL, NULL),
(7, 12, 17, '2026-02-28 16:00:00', '2026-02-28 16:00:00', '2026-03-14 16:00:00', 'returned', 0, NULL, NULL),
(8, 14, 20, '2026-02-28 16:00:00', '2026-02-28 16:00:00', '2026-03-14 16:00:00', 'returned', 0, NULL, NULL);

-- --------------------------------------------------------

--
-- Table structure for table `departments`
--

CREATE TABLE `departments` (
  `id` int(11) NOT NULL,
  `name` varchar(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `departments`
--

INSERT INTO `departments` (`id`, `name`) VALUES
(1, 'College of Computing Education'),
(2, 'College of Teacher Education'),
(3, 'College of Engineering Education');

-- --------------------------------------------------------

--
-- Table structure for table `genres`
--

CREATE TABLE `genres` (
  `id` int(11) NOT NULL,
  `name` varchar(255) DEFAULT NULL,
  `is_archived` tinyint(1) NOT NULL DEFAULT 0,
  `archived_at` datetime DEFAULT NULL,
  `archived_by` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `genres`
--

INSERT INTO `genres` (`id`, `name`, `is_archived`, `archived_at`, `archived_by`) VALUES
(1, 'Horror', 0, NULL, NULL),
(2, 'Self-Help & Psychology', 0, NULL, NULL),
(3, 'Thriller', 0, NULL, NULL),
(4, 'Science', 0, NULL, NULL),
(5, 'Science & Technology', 0, NULL, NULL),
(6, 'Humanities & Social Sciences', 0, NULL, NULL),
(7, 'Case Studies', 0, NULL, NULL),
(8, 'Literary Fiction', 0, NULL, NULL),
(9, 'Science Fiction & Fantasy', 0, NULL, NULL),
(10, 'Mystery', 0, NULL, NULL),
(11, 'Historical Fiction', 0, NULL, NULL),
(12, 'Romance', 0, NULL, NULL),
(13, 'Classics', 0, NULL, NULL),
(14, 'Literature Reviews', 0, NULL, NULL),
(15, 'Geography', 0, NULL, NULL),
(16, 'Agriculture', 0, NULL, NULL),
(17, 'Medicine', 1, '2026-03-01 05:28:48', NULL);

-- --------------------------------------------------------

--
-- Table structure for table `programs`
--

CREATE TABLE `programs` (
  `id` int(11) NOT NULL,
  `name` varchar(255) NOT NULL,
  `dept_id` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `programs`
--

INSERT INTO `programs` (`id`, `name`, `dept_id`) VALUES
(1, 'Bachelor of Science in Information Technology', 1),
(2, 'Bachelor of Science in Computer Science', 1),
(3, 'Bachelor of Science in Information Systems', 1),
(4, 'Bachelor of Library and Information Science', 1),
(5, 'Bachelor of Multimedia Arts', 1),
(6, 'Bachelor of Elementary Education', 2),
(7, 'Bachelor of Special Needs Education', 2),
(8, 'Bachelor of Physical Education', 2),
(9, 'Bachelor of Secondary Education Major in English', 2),
(10, 'Bachelor of Secondary Education Major in Filipino', 2),
(11, 'Bachelor of Secondary Education Major in Science', 2),
(12, 'Bachelor of Secondary Education Major in Mathematics', 2),
(13, 'Bachelor of Secondary Education Major in Social Studies', 2),
(14, 'Bachelor of Science in Civil Engineering', 3),
(15, 'Bachelor of Science in Electrical Engineering', 3),
(16, 'Bachelor of Science in Electronics Engineering', 3);

-- --------------------------------------------------------

--
-- Table structure for table `shelf_marks`
--

CREATE TABLE `shelf_marks` (
  `id` int(11) NOT NULL,
  `aisle` varchar(255) DEFAULT NULL,
  `section` varchar(255) DEFAULT NULL,
  `shelf` varchar(255) DEFAULT NULL,
  `is_archived` tinyint(1) NOT NULL DEFAULT 0,
  `archived_at` datetime DEFAULT NULL,
  `archived_by` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `shelf_marks`
--

INSERT INTO `shelf_marks` (`id`, `aisle`, `section`, `shelf`, `is_archived`, `archived_at`, `archived_by`) VALUES
(1, 'AISLE 1 – Humanities & Social Sciences', 'Self-Help & Psychology', 'HSS-PSY-01', 0, NULL, NULL),
(2, 'AISLE 1 – Humanities & Social Sciences', 'Humanities & Social Sciences', 'HSS-HUM-01', 0, NULL, NULL),
(3, 'AISLE 1 – Humanities & Social Sciences', 'Literature Reviews', 'HSS-LR-01', 0, NULL, NULL),
(4, 'AISLE 2 – Science & Technology', 'Science', 'ST-SCI-01', 0, NULL, NULL),
(5, 'AISLE 2 – Science & Technology', 'Science & Technology', 'ST-TECH-01', 0, NULL, NULL),
(6, 'AISLE 3 – Business & Case Studies', 'Case Studies', 'BUS-CS-01', 0, NULL, NULL),
(7, 'AISLE 4 – Literature & Fiction', 'Literary Fiction', 'LIT-LF-01', 0, NULL, NULL),
(8, 'AISLE 4 – Literature & Fiction', 'Science Fiction & Fantasy', 'LIT-SFF-01', 0, NULL, NULL),
(9, 'AISLE 4 – Literature & Fiction', 'Mystery', 'LIT-MYS-01', 0, NULL, NULL),
(10, 'AISLE 4 – Literature & Fiction', 'Thriller', 'LIT-THR-01', 0, NULL, NULL),
(11, 'AISLE 4 – Literature & Fiction', 'Horror', 'LIT-HOR-01', 0, NULL, NULL),
(12, 'AISLE 4 – Literature & Fiction', 'Romance', 'LIT-ROM-01', 1, '2026-03-01 05:29:07', NULL),
(13, 'AISLE 4 – Literature & Fiction', 'Historical Fiction', 'LIT-HF-01', 0, NULL, NULL),
(14, 'AISLE 4 – Literature & Fiction', 'Classics', 'LIT-CLA-01', 0, NULL, NULL);

-- --------------------------------------------------------

--
-- Table structure for table `transaction_logs`
--

CREATE TABLE `transaction_logs` (
  `transaction_id` int(11) NOT NULL,
  `transaction_datetime` datetime DEFAULT current_timestamp(),
  `actor_user_id` int(11) NOT NULL,
  `actor_role` varchar(50) DEFAULT NULL,
  `module` varchar(100) DEFAULT NULL,
  `action_type` varchar(50) DEFAULT NULL,
  `target_table` varchar(100) DEFAULT NULL,
  `target_record_id` int(11) DEFAULT NULL,
  `target_label` varchar(255) DEFAULT NULL,
  `status` varchar(50) DEFAULT NULL,
  `remarks` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `transaction_logs`
--

INSERT INTO `transaction_logs` (`transaction_id`, `transaction_datetime`, `actor_user_id`, `actor_role`, `module`, `action_type`, `target_table`, `target_record_id`, `target_label`, `status`, `remarks`) VALUES
(1, '2026-02-27 02:17:16', 8, 'librarian', 'Librarian', 'CREATE', NULL, NULL, 'lib@sample.com', 'Success', 'Account successfully created'),
(2, '2026-02-27 03:13:51', 9, 'librarian', 'Genre', 'CREATE', 'genres', NULL, 'Science', 'Success', 'Added new genre'),
(3, '2026-02-27 03:15:23', 8, NULL, 'Librarian', 'CREATE', NULL, NULL, 'lib2@sample.com', 'Success', 'Account successfully created'),
(4, '2026-02-27 03:15:47', 10, 'librarian', 'Genre', 'CREATE', 'genres', NULL, 'PE', 'Success', 'Added new genre'),
(5, '2026-02-27 03:16:55', 8, NULL, 'Admin', 'CREATE', NULL, NULL, 'admin2@sample.com', 'Success', 'Account successfully created'),
(6, '2026-02-27 03:23:26', 8, NULL, 'User', 'ARCHIVE', NULL, NULL, 'admin2@sample.com', 'Success', 'User archived (is_archived = 1)'),
(7, '2026-02-28 22:21:40', 9, 'librarian', 'Genre', 'UPDATE', 'genres', 2, 'Self-Help & Psychology', 'Success', 'Updated genre: Kids -> Self-Help & Psychology'),
(8, '2026-02-28 22:21:56', 9, 'librarian', 'Genre', 'UPDATE', 'genres', 5, 'Science & Technology', 'Success', 'Updated genre: PE -> Science & Technology'),
(9, '2026-02-28 22:22:08', 9, 'librarian', 'Genre', 'CREATE', 'genres', NULL, 'Humanities & Social Sciences', 'Success', 'Added new genre'),
(10, '2026-02-28 22:22:17', 9, 'librarian', 'Genre', 'CREATE', 'genres', NULL, 'Case Studies', 'Success', 'Added new genre'),
(11, '2026-02-28 22:22:26', 9, 'librarian', 'Genre', 'CREATE', 'genres', NULL, 'Literary Fiction', 'Success', 'Added new genre'),
(12, '2026-02-28 22:22:34', 9, 'librarian', 'Genre', 'CREATE', 'genres', NULL, 'Science Fiction & Fantasy', 'Success', 'Added new genre'),
(13, '2026-02-28 22:22:47', 9, 'librarian', 'Genre', 'CREATE', 'genres', NULL, 'Mystery', 'Success', 'Added new genre'),
(14, '2026-02-28 22:22:55', 9, 'librarian', 'Genre', 'CREATE', 'genres', NULL, 'Historical Fiction', 'Success', 'Added new genre'),
(15, '2026-02-28 22:23:10', 9, 'librarian', 'Genre', 'CREATE', 'genres', NULL, 'Romance', 'Success', 'Added new genre'),
(16, '2026-02-28 22:23:18', 9, 'librarian', 'Genre', 'CREATE', 'genres', NULL, 'Classics', 'Success', 'Added new genre'),
(17, '2026-02-28 22:23:39', 9, 'librarian', 'Genre', 'CREATE', 'genres', NULL, 'Literature Reviews', 'Success', 'Added new genre'),
(18, '2026-02-28 22:30:39', 9, 'librarian', 'Shelf Mark', 'CREATE', 'shelf_marks', NULL, 'Aisle AISLE 1 – Humanities & Social Sciences - Section Self-Help & Psychology - Shelf HSS-PSY-01', 'Success', 'Added new shelf mark'),
(19, '2026-02-28 22:31:09', 9, 'librarian', 'Shelf Mark', 'CREATE', 'shelf_marks', NULL, 'Aisle AISLE 1 – Humanities & Social Sciences - Section Humanities & Social Sciences - Shelf HSS-HUM-01', 'Success', 'Added new shelf mark'),
(20, '2026-02-28 22:31:59', 9, 'librarian', 'Shelf Mark', 'CREATE', 'shelf_marks', NULL, 'Aisle AISLE 1 – Humanities & Social Sciences - Section Literature Reviews - Shelf HSS-LR-01', 'Success', 'Added new shelf mark'),
(21, '2026-02-28 22:32:23', 9, 'librarian', 'Shelf Mark', 'CREATE', 'shelf_marks', NULL, 'Aisle AISLE 2 – Science & Technology - Section Science - Shelf ST-SCI-01', 'Success', 'Added new shelf mark'),
(22, '2026-02-28 22:32:47', 9, 'librarian', 'Shelf Mark', 'CREATE', 'shelf_marks', NULL, 'Aisle AISLE 2 – Science & Technology - Section Science & Technology - Shelf ST-TECH-01', 'Success', 'Added new shelf mark'),
(23, '2026-02-28 22:33:13', 9, 'librarian', 'Shelf Mark', 'CREATE', 'shelf_marks', NULL, 'Aisle AISLE 3 – Business & Case Studies - Section Case Studies - Shelf BUS-CS-01', 'Success', 'Added new shelf mark'),
(24, '2026-02-28 22:33:43', 9, 'librarian', 'Shelf Mark', 'CREATE', 'shelf_marks', NULL, 'Aisle AISLE 4 – Literature & Fiction - Section Literary Fiction - Shelf LIT-LF-01', 'Success', 'Added new shelf mark'),
(25, '2026-02-28 22:34:19', 9, 'librarian', 'Shelf Mark', 'CREATE', 'shelf_marks', NULL, 'Aisle AISLE 4 – Literature & Fiction - Section Science Fiction & Fantasy - Shelf LIT-SFF-01', 'Success', 'Added new shelf mark'),
(26, '2026-02-28 22:34:43', 9, 'librarian', 'Shelf Mark', 'CREATE', 'shelf_marks', NULL, 'Aisle AISLE 4 – Literature & Fiction - Section Mystery - Shelf LIT-MYS-01', 'Success', 'Added new shelf mark'),
(27, '2026-02-28 22:35:04', 9, 'librarian', 'Shelf Mark', 'CREATE', 'shelf_marks', NULL, 'Aisle AISLE 4 – Literature & Fiction - Section Thriller - Shelf LIT-THR-01', 'Success', 'Added new shelf mark'),
(28, '2026-02-28 22:35:36', 9, 'librarian', 'Shelf Mark', 'CREATE', 'shelf_marks', NULL, 'Aisle AISLE 4 – Literature & Fiction - Section Horror - Shelf LIT-HOR-01', 'Success', 'Added new shelf mark'),
(29, '2026-02-28 22:36:00', 9, 'librarian', 'Shelf Mark', 'CREATE', 'shelf_marks', NULL, 'Aisle AISLE 4 – Literature & Fiction - Section Romance - Shelf LIT-ROM-01', 'Success', 'Added new shelf mark'),
(30, '2026-02-28 22:36:29', 9, 'librarian', 'Shelf Mark', 'CREATE', 'shelf_marks', NULL, 'Aisle AISLE 4 – Literature & Fiction - Section Historical Fiction - Shelf LIT-HF-01', 'Success', 'Added new shelf mark'),
(31, '2026-02-28 22:37:08', 9, 'librarian', 'Shelf Mark', 'CREATE', 'shelf_marks', NULL, 'Aisle AISLE 4 – Literature & Fiction - Section Classics - Shelf LIT-CLA-01', 'Success', 'Added new shelf mark'),
(32, '2026-02-28 22:39:53', 9, 'librarian', 'Book Management', 'CREATE', 'books', NULL, 'Introduction to Modern Physics', 'Success', 'Added new book'),
(33, '2026-02-28 22:40:26', 9, 'librarian', 'Book Management', 'CREATE', 'books', NULL, 'Fundamentals of Biology', 'Success', 'Added new book'),
(34, '2026-02-28 22:40:59', 9, 'librarian', 'Book Management', 'CREATE', 'books', NULL, 'Computer Networks Explained', 'Success', 'Added new book'),
(35, '2026-02-28 22:41:31', 9, 'librarian', 'Book Management', 'CREATE', 'books', NULL, 'Database System Concepts', 'Success', 'Added new book'),
(36, '2026-02-28 22:42:09', 9, 'librarian', 'Book Management', 'CREATE', 'books', NULL, 'Principles of Marketing', 'Success', 'Added new book'),
(37, '2026-02-28 22:42:47', 9, 'librarian', 'Book Management', 'CREATE', 'books', NULL, 'Business Strategy Casebook', 'Success', 'Added new book'),
(38, '2026-02-28 22:43:18', 9, 'librarian', 'Book Management', 'CREATE', 'books', NULL, 'The Psychology of Human Behavior', 'Success', 'Added new book'),
(39, '2026-02-28 22:43:48', 9, 'librarian', 'Book Management', 'CREATE', 'books', NULL, 'Social Science Research Methods', 'Success', 'Added new book'),
(40, '2026-02-28 22:46:23', 9, 'librarian', 'Book Management', 'CREATE', 'books', NULL, 'Writing the Literature Review', 'Success', 'Added new book'),
(41, '2026-02-28 22:46:52', 9, 'librarian', 'Book Management', 'CREATE', 'books', NULL, 'Research Design and Literature Studies', 'Success', 'Added new book'),
(42, '2026-02-28 22:47:17', 9, 'librarian', 'Book Management', 'CREATE', 'books', NULL, 'Pride and Prejudice', 'Success', 'Added new book'),
(43, '2026-02-28 22:47:55', 9, 'librarian', 'Book Management', 'CREATE', 'books', NULL, '1984', 'Success', 'Added new book'),
(44, '2026-02-28 22:48:35', 9, 'librarian', 'Book Management', 'CREATE', 'books', NULL, 'The Hobbit', 'Success', 'Added new book'),
(45, '2026-02-28 22:49:01', 9, 'librarian', 'Book Management', 'CREATE', 'books', NULL, 'Dune', 'Success', 'Added new book'),
(46, '2026-02-28 22:49:33', 9, 'librarian', 'Book Management', 'CREATE', 'books', NULL, 'Sherlock Holmes: The Complete Novels', 'Success', 'Added new book'),
(47, '2026-02-28 22:50:12', 9, 'librarian', 'Book Management', 'CREATE', 'books', NULL, 'The Da Vinci Code', 'Success', 'Added new book'),
(48, '2026-02-28 22:50:37', 9, 'librarian', 'Book Management', 'CREATE', 'books', NULL, 'The Shining', 'Success', 'Added new book'),
(49, '2026-02-28 22:51:03', 9, 'librarian', 'Book Management', 'CREATE', 'books', NULL, 'The Notebook', 'Success', 'Added new book'),
(50, '2026-02-28 22:51:34', 9, 'librarian', 'Book Management', 'CREATE', 'books', NULL, 'The Book Thief', 'Success', 'Added new book'),
(51, '2026-02-28 22:52:29', 9, 'librarian', 'Book Management', 'CREATE', 'books', NULL, 'To Kill a Mockingbird', 'Success', 'Added new book'),
(52, '2026-02-28 23:00:37', 9, 'librarian', 'Genre', 'CREATE', 'genres', NULL, 'Geography', 'Success', 'Added new genre'),
(53, '2026-02-28 23:11:04', 9, 'librarian', 'Genre', 'CREATE', 'genres', NULL, 'Agriculture', 'Success', 'Added new genre'),
(54, '2026-02-28 23:11:56', 9, 'librarian', 'Genre', 'CREATE', 'genres', NULL, 'Medicine', 'Success', 'Added new genre'),
(55, '2026-02-28 23:56:57', 8, NULL, 'User', 'UPDATE', NULL, NULL, 'stud@sample.com', 'Success', 'User updated'),
(56, '2026-02-28 23:57:10', 8, NULL, 'User', 'UPDATE', NULL, NULL, 'faculty2@sample.com', 'Success', 'User updated'),
(57, '2026-02-28 23:58:42', 11, NULL, 'Librarian', 'CREATE', NULL, NULL, 'lib4@sample.com', 'Success', 'Account successfully created'),
(58, '2026-02-28 23:59:17', 11, NULL, 'User', 'UPDATE', NULL, NULL, 'lib3@sample.com', 'Success', 'User updated'),
(59, '2026-02-28 23:59:45', 11, NULL, 'User', 'ARCHIVE', NULL, NULL, 'lib3@sample.com', 'Success', 'User archived (is_archived = 1)'),
(60, '2026-03-01 00:00:31', 8, NULL, 'User', 'ARCHIVE', NULL, NULL, 'lib3@sample.com', 'Success', 'User archived (is_archived = 1)'),
(61, '2026-03-01 00:01:48', 9, 'librarian', 'Borrowing', 'BORROW', 'borrow_records', 1, 'Borrow Record', 'Success', 'Borrowing recorded'),
(62, '2026-03-01 00:02:00', 9, 'librarian', 'Borrowing', 'BORROW', 'borrow_records', 2, 'Borrow Record', 'Success', 'Borrowing recorded'),
(63, '2026-03-01 00:02:07', 9, 'librarian', 'Borrowing', 'RETURN', 'borrow_records', 2, 'Borrow Record', 'Success', 'Book returned'),
(64, '2026-03-01 00:02:17', 9, 'librarian', 'Borrowing', 'BORROW', 'borrow_records', 3, 'Borrow Record', 'Success', 'Borrowing recorded'),
(65, '2026-03-01 00:02:27', 9, 'librarian', 'Borrowing', 'BORROW', 'borrow_records', 4, 'Borrow Record', 'Success', 'Borrowing recorded'),
(66, '2026-03-01 00:03:28', 10, 'librarian', 'Borrowing', 'BORROW', 'borrow_records', 5, 'Borrow Record', 'Success', 'Borrowing recorded'),
(67, '2026-03-01 00:03:55', 10, 'librarian', 'Borrowing', 'RETURN', 'borrow_records', 5, 'Borrow Record', 'Success', 'Book returned'),
(68, '2026-03-01 00:04:22', 10, 'librarian', 'Borrowing', 'BORROW', 'borrow_records', 6, 'Borrow Record', 'Success', 'Borrowing recorded'),
(69, '2026-03-01 00:04:31', 10, 'librarian', 'Borrowing', 'BORROW', 'borrow_records', 7, 'Borrow Record', 'Success', 'Borrowing recorded'),
(70, '2026-03-01 00:04:36', 10, 'librarian', 'Borrowing', 'RETURN', 'borrow_records', 7, 'Borrow Record', 'Success', 'Book returned'),
(71, '2026-03-01 00:04:46', 10, 'librarian', 'Borrowing', 'BORROW', 'borrow_records', 8, 'Borrow Record', 'Success', 'Borrowing recorded'),
(72, '2026-03-01 00:05:36', 10, 'librarian', 'Borrowing', 'RETURN', 'borrow_records', 8, 'Borrow Record', 'Success', 'Book returned'),
(73, '2026-03-01 00:06:15', 10, 'librarian', 'Borrowing', 'RETURN', 'borrow_records', 3, 'Borrow Record', 'Success', 'Book returned'),
(74, '2026-03-01 00:07:12', 10, 'librarian', 'Genre', 'ARCHIVE', 'genres', 17, 'Medicine', 'Success', 'Archived genre'),
(75, '2026-03-01 00:08:13', 10, 'librarian', 'Book Management', 'ARCHIVE', 'books', 18, 'The Notebook', 'Success', 'Archived book'),
(76, '2026-03-01 00:08:26', 10, 'librarian', 'Shelf Mark', 'ARCHIVE', 'shelf_marks', 12, 'Aisle AISLE 4 – Literature & Fiction - Section Romance - Shelf LIT-ROM-01', 'Success', 'Archived shelf mark'),
(77, '2026-03-01 00:08:52', 10, 'librarian', 'Borrowing', 'ARCHIVE', 'borrow_records', 2, 'Borrow Record', 'Success', 'Borrow record archived'),
(78, '2026-03-01 00:08:59', 10, 'librarian', 'Archive', 'RESTORE', 'borrow_records', 2, 'Borrow Record', 'Success', 'Restored from archive'),
(79, '2026-03-01 00:09:13', 10, 'librarian', 'Borrowing', 'ARCHIVE', 'borrow_records', 8, 'Borrow Record', 'Success', 'Borrow record archived'),
(80, '2026-03-01 00:39:17', 8, NULL, 'Librarian', 'CREATE', NULL, NULL, 'lib4@sample.com', 'Success', 'Account successfully created'),
(81, '2026-03-01 01:33:11', 8, NULL, 'User', 'ARCHIVE', NULL, NULL, 'lib4@sample.com', 'Success', 'User archived (is_archived = 1)'),
(82, '2026-03-01 04:40:34', 8, NULL, 'Admin', 'CREATE', NULL, NULL, 'admin3@sample.com', 'Success', 'Account successfully created'),
(83, '2026-03-01 04:41:19', 8, NULL, 'Librarian', 'CREATE', NULL, NULL, 'lib5@sample.com', 'Success', 'Account successfully created'),
(84, '2026-03-01 05:00:32', 8, NULL, 'Librarian', 'CREATE', NULL, NULL, 'lib6@sample.com', 'Success', 'Account successfully created'),
(85, '2026-03-01 05:28:41', 9, 'librarian', 'Archive', 'RESTORE', 'genres', 17, 'Genre', 'Success', 'Restored from archive'),
(86, '2026-03-01 05:28:48', 9, 'librarian', 'Genre', 'ARCHIVE', 'genres', 17, 'Medicine', 'Success', 'Archived genre'),
(87, '2026-03-01 05:28:57', 9, 'librarian', 'Archive', 'RESTORE', 'shelf_marks', 12, 'Shelf Mark', 'Success', 'Restored from archive'),
(88, '2026-03-01 05:29:07', 9, 'librarian', 'Shelf Mark', 'ARCHIVE', 'shelf_marks', 12, 'Aisle AISLE 4 – Literature & Fiction - Section Romance - Shelf LIT-ROM-01', 'Success', 'Archived shelf mark'),
(89, '2026-03-01 05:29:16', 9, 'librarian', 'Archive', 'RESTORE', 'books', 18, 'Book', 'Success', 'Restored from archive'),
(90, '2026-03-01 05:29:40', 9, 'librarian', 'Book Management', 'ARCHIVE', 'books', 1, 'Introduction to Modern Physics', 'Success', 'Archived book'),
(91, '2026-03-01 05:29:51', 9, 'librarian', 'Archive', 'RESTORE', 'borrow_records', 8, 'Borrow Record', 'Success', 'Restored from archive'),
(92, '2026-03-01 05:29:59', 9, 'librarian', 'Borrowing', 'ARCHIVE', 'borrow_records', 2, 'Borrow Record', 'Success', 'Borrow record archived');

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `id` int(11) NOT NULL,
  `name` varchar(255) NOT NULL,
  `email` varchar(255) NOT NULL,
  `password` varchar(255) NOT NULL,
  `role` varchar(255) DEFAULT NULL,
  `student_faculty_id` varchar(255) DEFAULT NULL,
  `dept_id` int(11) DEFAULT NULL,
  `prog_id` int(11) DEFAULT NULL,
  `year_level` int(11) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `is_archived` tinyint(1) NOT NULL DEFAULT 0,
  `archived_at` datetime DEFAULT NULL,
  `deleted_by` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`id`, `name`, `email`, `password`, `role`, `student_faculty_id`, `dept_id`, `prog_id`, `year_level`, `created_at`, `is_archived`, `archived_at`, `deleted_by`) VALUES
(8, 'Carlos Ramirez', 'admin@sample.com', 'Password123', 'admin', NULL, NULL, NULL, NULL, '2026-02-26 18:16:09', 0, NULL, NULL),
(9, 'Karla Bustamante', 'lib@sample.com', 'pbkdf2_sha256$200000$+sZaA5PQhmI4dLjxJxqitQ==$hEcD3RmaziK8QwEbvTzBAEHDLj/OQIYvZVip1TAXmVc=', 'librarian', NULL, NULL, NULL, NULL, '2026-02-26 18:17:16', 0, NULL, NULL),
(10, 'Kate Ramirez', 'lib2@sample.com', 'pbkdf2_sha256$200000$z3oTYIw0ChtMmZWcp6WrxQ==$3FCtNtrmlvfpRJDDDt6qcJ41LC0KBVkf/CUwvLvdNgg=', 'librarian', NULL, NULL, NULL, NULL, '2026-02-26 19:15:23', 0, NULL, NULL),
(11, 'Shan Suesta', 'admin2@sample.com', 'pbkdf2_sha256$200000$Bka2miuRGw65uPQp4g2Jug==$7UDAcgui/886IMBE+eQ0jqzhH6JFNBS6S4mwNWSDYDM=', 'admin', NULL, NULL, NULL, NULL, '2026-02-26 19:16:55', 0, NULL, NULL),
(12, 'Angelic Mary Nicole Lauronilla', 'stud@sample.com', 'pbkdf2_sha256$200000$UkUppYmMbv7cXeBpRYPvyg==$LEsSiaP7CGrFZ0EnyXGqmh/8cTQKN07fCiSV4V/8nkM=', 'student', '890765', 1, 1, 2, '2026-02-28 15:24:38', 0, NULL, NULL),
(13, 'Patricia Anne Villanueva', 'stud2@sample.com', 'pbkdf2_sha256$200000$/Xhc30lBHeLvTSuJbEfX6g==$bxRU2QtSq2OMPWS2ju0FQqdRBfgrHZ39JpSQsQ0Ue4o=', 'student', '985746', 3, 15, 2, '2026-02-28 15:25:33', 0, NULL, NULL),
(14, 'Camille Joy Ramirez', 'stud3@sample.com', 'pbkdf2_sha256$200000$81y+hcF2ZMI3g0mQmFyl1A==$0mYeemi6Rb0oh43jED+cnI3R4r44uSQSw+CmIrAsRPo=', 'student', '654853', 2, 9, 2, '2026-02-28 15:26:27', 0, NULL, NULL),
(15, 'Hannah Louise Morales', 'faculty@sample.com', 'pbkdf2_sha256$200000$UI89eNgPP29N2tJNzNWYoA==$UVBYX+EkTQhLzgwTISyeIaktu2fN1ytfjsA+qqDtSwc=', 'faculty', '569852', 1, NULL, NULL, '2026-02-28 15:27:43', 0, NULL, NULL),
(16, 'Adrian Kyle Torres', 'faculty2@sample.com', 'pbkdf2_sha256$200000$kRzeyZKEPhEw2Bto05m5KQ==$2Bn5+UThMcpQLs4MNVNfXrU5c8YKt5YVPiKKbXxmN/A=', 'faculty', '326958', 2, NULL, NULL, '2026-02-28 15:28:22', 0, NULL, NULL),
(17, 'Nathaniel John Herrera', 'faculty3@sample.com', 'pbkdf2_sha256$200000$xy/UO73KiUaZuyUkiNYoSA==$OdqwZ7mDXWYYF8dLZkZQN41DVMj29nD/eSOBaQKR83Y=', 'faculty', '5293214', 3, NULL, NULL, '2026-02-28 15:29:21', 0, NULL, NULL),
(18, 'Katrina Mae Rivera', 'lib3@sample.com', 'pbkdf2_sha256$200000$YMhaa3Wixz1yXeyLoSi+KA==$YgL9hA/gsTWryoRLRonsobd9SJ79U3IWX6+12au4eKI=', 'librarian', NULL, NULL, NULL, NULL, '2026-02-28 15:58:42', 0, NULL, NULL),
(19, 'Bea Marie Fernandez', 'lib4@sample.com', 'pbkdf2_sha256$200000$NDIFREMPFACDXzUXEeRZPQ==$70CzAtsyMzqC1Cdbc3WX+CMqp96QWjw0CmyOK8Ce7Xw=', 'librarian', NULL, NULL, NULL, NULL, '2026-02-28 16:39:17', 1, '2026-03-01 01:33:11', 8),
(20, 'Brett Juana', 'admin3@sample.com', 'pbkdf2_sha256$200000$udj5Ci+egtfg21iqw1/hNw==$x0eGMy/b5JAIocR9xkv/L8y2kv1Cds2K6ky+wYq48Lg=', 'admin', NULL, NULL, NULL, NULL, '2026-02-28 20:40:34', 0, NULL, NULL),
(21, 'Isha Mazuela', 'lib5@sample.com', 'pbkdf2_sha256$200000$BywgqrPuimSdbR3JkdVYDw==$krEBHj4f2DaI5yl52iY6Tl+jgTKfXK0xVCtXwhWGPC8=', 'librarian', NULL, NULL, NULL, NULL, '2026-02-28 20:41:19', 0, NULL, NULL),
(22, 'Dan Piera', 'lib6@sample.com', 'pbkdf2_sha256$200000$kJLfXlDIASchaEyistmKJQ==$FL9JzeHD84UvWWvYq4ftNWbXBKVJSJwkAkStbJbH9P0=', 'librarian', NULL, NULL, NULL, NULL, '2026-02-28 21:00:32', 0, NULL, NULL);

--
-- Indexes for dumped tables
--

--
-- Indexes for table `books`
--
ALTER TABLE `books`
  ADD PRIMARY KEY (`id`),
  ADD KEY `shelf_mark_id` (`shelf_mark_id`),
  ADD KEY `genre_id` (`genre_id`);

--
-- Indexes for table `borrow_records`
--
ALTER TABLE `borrow_records`
  ADD PRIMARY KEY (`id`),
  ADD KEY `user_id` (`user_id`),
  ADD KEY `book_id` (`book_id`);

--
-- Indexes for table `departments`
--
ALTER TABLE `departments`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `genres`
--
ALTER TABLE `genres`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `programs`
--
ALTER TABLE `programs`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_programs_departments` (`dept_id`);

--
-- Indexes for table `shelf_marks`
--
ALTER TABLE `shelf_marks`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `transaction_logs`
--
ALTER TABLE `transaction_logs`
  ADD PRIMARY KEY (`transaction_id`),
  ADD KEY `fk_transaction_user` (`actor_user_id`);

--
-- Indexes for table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `email` (`email`),
  ADD KEY `dept_id` (`dept_id`),
  ADD KEY `prog_id` (`prog_id`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `books`
--
ALTER TABLE `books`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=21;

--
-- AUTO_INCREMENT for table `borrow_records`
--
ALTER TABLE `borrow_records`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- AUTO_INCREMENT for table `departments`
--
ALTER TABLE `departments`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT for table `genres`
--
ALTER TABLE `genres`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=18;

--
-- AUTO_INCREMENT for table `programs`
--
ALTER TABLE `programs`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=17;

--
-- AUTO_INCREMENT for table `shelf_marks`
--
ALTER TABLE `shelf_marks`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=15;

--
-- AUTO_INCREMENT for table `transaction_logs`
--
ALTER TABLE `transaction_logs`
  MODIFY `transaction_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=93;

--
-- AUTO_INCREMENT for table `users`
--
ALTER TABLE `users`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=23;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `books`
--
ALTER TABLE `books`
  ADD CONSTRAINT `books_ibfk_1` FOREIGN KEY (`shelf_mark_id`) REFERENCES `shelf_marks` (`id`),
  ADD CONSTRAINT `books_ibfk_2` FOREIGN KEY (`genre_id`) REFERENCES `genres` (`id`);

--
-- Constraints for table `borrow_records`
--
ALTER TABLE `borrow_records`
  ADD CONSTRAINT `borrow_records_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`),
  ADD CONSTRAINT `borrow_records_ibfk_2` FOREIGN KEY (`book_id`) REFERENCES `books` (`id`);

--
-- Constraints for table `programs`
--
ALTER TABLE `programs`
  ADD CONSTRAINT `fk_programs_departments` FOREIGN KEY (`dept_id`) REFERENCES `departments` (`id`) ON UPDATE CASCADE;

--
-- Constraints for table `transaction_logs`
--
ALTER TABLE `transaction_logs`
  ADD CONSTRAINT `fk_transaction_user` FOREIGN KEY (`actor_user_id`) REFERENCES `users` (`id`) ON UPDATE CASCADE;

--
-- Constraints for table `users`
--
ALTER TABLE `users`
  ADD CONSTRAINT `users_ibfk_1` FOREIGN KEY (`dept_id`) REFERENCES `departments` (`id`),
  ADD CONSTRAINT `users_ibfk_2` FOREIGN KEY (`prog_id`) REFERENCES `programs` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
