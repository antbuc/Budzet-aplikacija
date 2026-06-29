/*
SQLyog Community v13.3.0 (64 bit)
MySQL - 8.0.41 : Database - budget
*********************************************************************
*/

/*!40101 SET NAMES utf8 */;

/*!40101 SET SQL_MODE=''*/;

/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;
CREATE DATABASE /*!32312 IF NOT EXISTS*/`budget` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;

USE `budget`;

/*Table structure for table `unos` */

DROP TABLE IF EXISTS `unos`;

CREATE TABLE `unos` (
  `id` int NOT NULL AUTO_INCREMENT,
  `datum` date NOT NULL,
  `iznos` decimal(10,2) NOT NULL,
  `kategorija` varchar(50) NOT NULL,
  `vrsta` enum('prihod','trošak') NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

/*Data for the table `unos` */

insert  into `unos`(`id`,`datum`,`iznos`,`kategorija`,`vrsta`) values 
(1,'2025-10-05',900.00,'studentski posao','prihod'),
(2,'2025-10-10',350.00,'stanarina','trošak'),
(3,'2025-11-04',200.00,'stipendija','prihod'),
(4,'2025-11-15',30.00,'mobitel','trošak'),
(5,'2025-12-15',600.00,'studentski posao','prihod'),
(6,'2025-12-13',200.00,'izlazak','trošak'),
(7,'2025-12-07',100.00,'poklon','prihod'),
(8,'2025-12-10',350.00,'stanarina','trošak'),
(9,'2025-12-09',100.00,'hrana','trošak');

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;
