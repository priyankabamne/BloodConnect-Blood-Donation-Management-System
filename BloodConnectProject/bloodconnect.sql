CREATE TABLE `blood_inventory` (
  `blood_group` varchar(10) NOT NULL,
  `units` int(11) DEFAULT 5,
  PRIMARY KEY (`blood_group`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;

CREATE TABLE `donations` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `donor_id` int(11) NOT NULL,
  `donation_date` varchar(50) NOT NULL,
  `center_name` varchar(255) NOT NULL,
  `status` varchar(50) DEFAULT 'Scheduled',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;

CREATE TABLE `hospital_requests` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `hospital_name` varchar(255) NOT NULL,
  `patient_name` varchar(255) DEFAULT 'Emergency Patient',
  `blood_group` varchar(10) NOT NULL,
  `units` int(11) DEFAULT 1,
  `urgency` varchar(50) DEFAULT 'Urgent',
  `status` varchar(50) DEFAULT 'Pending',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;

CREATE TABLE `records` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `full_name` varchar(255) NOT NULL,
  `role` varchar(50) NOT NULL,
  `age` int(11) DEFAULT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `blood_group` varchar(10) NOT NULL,
  `health_issue` varchar(255) DEFAULT NULL,
  `health_details` text DEFAULT NULL,
  `report_filename` varchar(255) DEFAULT NULL,
  `last_donated` varchar(50) DEFAULT NULL,
  `state` varchar(100) DEFAULT NULL,
  `district` varchar(100) DEFAULT NULL,
  `mandal` varchar(100) DEFAULT NULL,
  `town` varchar(100) DEFAULT NULL,
  `status` varchar(50) DEFAULT 'Pending',
  `email` varchar(255) DEFAULT NULL,
  `password` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=25 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;