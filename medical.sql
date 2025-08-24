-- MySQL dump 10.13  Distrib 8.0.32, for Win64 (x86_64)
--
-- Host: localhost    Database: medical
-- ------------------------------------------------------
-- Server version	8.0.32

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `admin`
--

DROP TABLE IF EXISTS `admin`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `admin` (
  `admin_id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(50) NOT NULL,
  `email` varchar(100) NOT NULL,
  `password` varchar(100) NOT NULL,
  `role` enum('Super Admin','Moderator','Administrator') DEFAULT 'Moderator',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`admin_id`),
  UNIQUE KEY `username` (`username`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `admin`
--

LOCK TABLES `admin` WRITE;
/*!40000 ALTER TABLE `admin` DISABLE KEYS */;
INSERT INTO `admin` VALUES (1,'Meghana','meghana@gmail.com','meghana123','Administrator','2025-03-10 10:51:45');
/*!40000 ALTER TABLE `admin` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `appointments`
--

DROP TABLE IF EXISTS `appointments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `appointments` (
  `appointment_id` int NOT NULL AUTO_INCREMENT,
  `patient_id` int DEFAULT NULL,
  `doctor_id` int DEFAULT NULL,
  `date` date NOT NULL,
  `time` time NOT NULL,
  `status` enum('Pending','Accepted','Completed') NOT NULL DEFAULT 'Pending',
  PRIMARY KEY (`appointment_id`),
  KEY `patient_id` (`patient_id`),
  CONSTRAINT `appointments_ibfk_1` FOREIGN KEY (`patient_id`) REFERENCES `patients` (`patient_id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `appointments`
--

LOCK TABLES `appointments` WRITE;
/*!40000 ALTER TABLE `appointments` DISABLE KEYS */;
INSERT INTO `appointments` VALUES (1,4,261,'2025-04-07','17:53:00','Completed'),(2,2,261,'2025-04-07','11:55:00','Completed'),(3,5,580,'2025-04-11','14:30:00','Completed'),(4,5,261,'2025-04-12','17:30:00','Completed'),(5,5,580,'2025-04-12','17:30:00','Completed');
/*!40000 ALTER TABLE `appointments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `medical_records`
--

DROP TABLE IF EXISTS `medical_records`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `medical_records` (
  `record_id` int NOT NULL AUTO_INCREMENT,
  `patient_id` int NOT NULL,
  `file_name` varchar(255) NOT NULL,
  `file_path` varchar(255) NOT NULL,
  `uploaded_date` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `prescription` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`record_id`),
  KEY `patient_id` (`patient_id`),
  CONSTRAINT `medical_records_ibfk_1` FOREIGN KEY (`patient_id`) REFERENCES `patients` (`patient_id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `medical_records`
--

LOCK TABLES `medical_records` WRITE;
/*!40000 ALTER TABLE `medical_records` DISABLE KEYS */;
INSERT INTO `medical_records` VALUES (1,4,'CO3_QUIZ__Attempt_review_1.pdf','static/uploads\\CO3_QUIZ__Attempt_review_1.pdf','2025-04-06 12:43:20','4_CO3 QUIZ_ Attempt review (1).pdf'),(2,2,'SLP_9.pdf','static/uploads\\SLP_9.pdf','2025-04-07 03:52:16','2_CO3 QUIZ_ Attempt review (1).pdf'),(3,5,'Radhika_Medical_History.pdf','static/uploads\\Radhika_Medical_History.pdf','2025-04-09 06:03:52','5_5_Radhika_Prescription.pdf'),(4,5,'Radhika_Medical_History.pdf','static/uploads\\Radhika_Medical_History.pdf','2025-04-11 11:02:53','5_5_Radhika_Prescription.pdf'),(5,5,'Radhika_Medical_History.pdf','static/uploads\\Radhika_Medical_History.pdf','2025-04-11 11:10:40','5_5_Radhika_Prescription.pdf');
/*!40000 ALTER TABLE `medical_records` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `patients`
--

DROP TABLE IF EXISTS `patients`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `patients` (
  `patient_id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `age` int NOT NULL,
  `gender` varchar(10) NOT NULL,
  `address` text NOT NULL,
  `city` varchar(50) NOT NULL,
  `phone_number` varchar(15) NOT NULL,
  `email` varchar(100) NOT NULL,
  `password` varchar(255) NOT NULL,
  PRIMARY KEY (`patient_id`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `patients`
--

LOCK TABLES `patients` WRITE;
/*!40000 ALTER TABLE `patients` DISABLE KEYS */;
INSERT INTO `patients` VALUES (2,'John Doe',27,'Male','123 Street, Area','New York','1234567890','johndoe@example.com','securepassword123'),(4,'ABC',33,'female','123 abc street','newyork','3625172834','saimeghana878@gmail.com','abc@123'),(5,'Radhika',20,'female','123 Street, Area','New York City','2341356234','radhika@gmail.com','radhika123');
/*!40000 ALTER TABLE `patients` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `recent_activities`
--

DROP TABLE IF EXISTS `recent_activities`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `recent_activities` (
  `activity_id` int NOT NULL AUTO_INCREMENT,
  `action` varchar(255) NOT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `status` varchar(50) NOT NULL,
  PRIMARY KEY (`activity_id`)
) ENGINE=InnoDB AUTO_INCREMENT=73 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `recent_activities`
--

LOCK TABLES `recent_activities` WRITE;
/*!40000 ALTER TABLE `recent_activities` DISABLE KEYS */;
INSERT INTO `recent_activities` VALUES (1,'New Patient Registered: abc@gmail.com','2025-03-28 05:25:25','Active'),(2,'Appointment Booked by Patient ID: 2','2025-03-28 10:24:11','Pending'),(3,'Appointment Booked by Patient ID: 2','2025-03-28 10:33:15','Pending'),(4,'Doctor Accepted Appointment ID: 4','2025-03-28 10:43:28','Approved'),(5,'Doctor Accepted Appointment ID: 5','2025-03-28 10:43:29','Approved'),(6,'Doctor Uploaded File for Patient ID: 2','2025-03-28 10:44:46','Completed'),(7,'Appointment Booked by Patient ID: 4','2025-03-29 04:21:23','Pending'),(8,'Doctor Accepted Appointment ID: 6','2025-03-29 04:21:28','Approved'),(9,'Doctor Accepted Appointment ID: 6','2025-03-29 04:21:39','Approved'),(10,'Appointment Booked by Patient ID: 4','2025-04-04 04:19:37','Pending'),(11,'Doctor Accepted Appointment ID: 7','2025-04-04 04:20:54','Approved'),(12,'Doctor Accepted Appointment ID: 7','2025-04-04 04:26:32','Approved'),(13,'Doctor Uploaded File for Patient ID: 2','2025-04-05 04:58:52','Completed'),(14,'Appointment Booked by Patient ID: 4','2025-04-05 05:24:35','Pending'),(15,'Prescription Uploaded for Patient ID: 4','2025-04-05 05:34:55','Completed'),(16,'Doctor Accepted Appointment ID: 8','2025-04-05 05:34:59','Approved'),(17,'Prescription Uploaded for Patient ID: 2','2025-04-05 05:35:19','Completed'),(18,'Prescription Uploaded for Patient ID: 4','2025-04-05 05:35:30','Completed'),(19,'Appointment Booked by Patient ID: 4','2025-04-05 06:02:55','Pending'),(20,'Doctor Accepted Appointment ID: 9','2025-04-05 06:03:01','Approved'),(21,'Doctor Uploaded File for Patient ID: 2','2025-04-05 06:03:14','Completed'),(22,'Prescription Uploaded for Patient ID: 2','2025-04-05 06:03:28','Completed'),(23,'Doctor Uploaded File for Patient ID: 4','2025-04-05 06:03:39','Completed'),(24,'Prescription Uploaded for Patient ID: 2','2025-04-05 06:04:00','Completed'),(25,'Prescription Uploaded for Patient ID: 4','2025-04-05 06:06:49','Completed'),(26,'Prescription Uploaded for Patient ID: 2','2025-04-05 06:07:11','Completed'),(27,'Prescription Uploaded for Patient ID: 4','2025-04-05 06:07:29','Completed'),(28,'Prescription Uploaded for Patient ID: 2','2025-04-05 06:12:41','Completed'),(29,'Prescription Uploaded for Patient ID: 2','2025-04-05 06:13:07','Completed'),(30,'Appointment Booked by Patient ID: 4','2025-04-05 06:14:17','Pending'),(31,'Prescription Uploaded for Patient ID: 4','2025-04-05 06:14:44','Completed'),(32,'Prescription Uploaded for Patient ID: 4','2025-04-05 06:16:22','Completed'),(33,'Prescription Uploaded for Patient ID: 4','2025-04-05 06:36:10','Completed'),(34,'Doctor Accepted Appointment ID: 1','2025-04-05 06:36:32','Approved'),(35,'Prescription Uploaded for Patient ID: 4','2025-04-05 06:36:43','Completed'),(36,'Appointment Booked by Patient ID: 2','2025-04-06 11:43:38','Pending'),(37,'Appointment Booked by Patient ID: 2','2025-04-06 11:43:53','Pending'),(38,'Doctor Uploaded File for Patient ID: 2','2025-04-06 11:44:11','Completed'),(39,'Prescription Uploaded for Patient ID: 2','2025-04-06 11:44:22','Completed'),(40,'Appointment Booked by Patient ID: 2','2025-04-06 11:47:05','Pending'),(41,'Appointment Booked by Patient ID: 4','2025-04-06 11:47:23','Pending'),(42,'Doctor Accepted Appointment ID: 2','2025-04-06 11:47:30','Approved'),(43,'Doctor Accepted Appointment ID: 1','2025-04-06 11:47:31','Approved'),(44,'Doctor Uploaded File for Patient ID: 2','2025-04-06 11:47:40','Completed'),(45,'Doctor Uploaded File for Patient ID: 4','2025-04-06 11:47:52','Completed'),(46,'Prescription Uploaded for Patient ID: 2','2025-04-06 11:48:35','Completed'),(47,'Prescription Uploaded for Patient ID: 4','2025-04-06 11:49:10','Completed'),(48,'Appointment Booked by Patient ID: 4','2025-04-06 12:23:13','Pending'),(49,'Appointment Booked by Patient ID: 2','2025-04-06 12:23:39','Pending'),(50,'Doctor Accepted Appointment ID: 2','2025-04-06 12:29:57','Approved'),(51,'Doctor Uploaded File for Patient ID: 4','2025-04-06 12:43:19','Completed'),(52,'Prescription Uploaded for Patient ID: 4','2025-04-07 01:04:40','Completed'),(53,'Prescription Uploaded for Patient ID: 4','2025-04-07 01:21:33','Completed'),(54,'Prescription Uploaded for Patient ID: 4','2025-04-07 01:23:18','Completed'),(55,'Doctor Accepted Appointment ID: 1','2025-04-07 02:00:44','Approved'),(56,'Prescription Uploaded for Patient ID: 4','2025-04-07 02:07:33','Completed'),(57,'Prescription Uploaded for Patient ID: 2','2025-04-07 03:51:05','Completed'),(58,'Doctor Uploaded File for Patient ID: 2','2025-04-07 03:52:15','Completed'),(59,'Prescription Uploaded for Patient ID: 2','2025-04-07 03:52:25','Completed'),(60,'New Patient Registered: radhika@gmail.com','2025-04-09 03:03:27','Active'),(61,'Appointment Booked by Patient ID: 5','2025-04-09 05:59:09','Pending'),(62,'Doctor Accepted Appointment ID: 3','2025-04-09 06:00:50','Approved'),(63,'Doctor Uploaded File for Patient ID: 5','2025-04-09 06:03:51','Completed'),(64,'Prescription Uploaded for Patient ID: 5','2025-04-09 06:03:59','Completed'),(65,'Appointment Booked by Patient ID: 5','2025-04-11 10:55:21','Pending'),(66,'Doctor Accepted Appointment ID: 4','2025-04-11 10:55:53','Approved'),(67,'Doctor Uploaded File for Patient ID: 5','2025-04-11 11:02:53','Completed'),(68,'Prescription Uploaded for Patient ID: 5','2025-04-11 11:03:22','Completed'),(69,'Appointment Booked by Patient ID: 5','2025-04-11 11:10:04','Pending'),(70,'Doctor Accepted Appointment ID: 5','2025-04-11 11:10:23','Approved'),(71,'Doctor Uploaded File for Patient ID: 5','2025-04-11 11:10:40','Completed'),(72,'Prescription Uploaded for Patient ID: 5','2025-04-11 11:11:35','Completed');
/*!40000 ALTER TABLE `recent_activities` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-04-18 10:01:20
