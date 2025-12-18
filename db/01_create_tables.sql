DROP DATABASE IF EXISTS notary_office;
CREATE DATABASE notary_office
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE notary_office;

CREATE TABLE offices (
    office_id    INT AUTO_INCREMENT PRIMARY KEY,
    office_name  VARCHAR(100) NOT NULL,
    address      VARCHAR(255) NOT NULL,
    phone        VARCHAR(30),
    email        VARCHAR(100)
) ENGINE=InnoDB;


CREATE TABLE system_users (
    user_id      INT AUTO_INCREMENT PRIMARY KEY,
    username     VARCHAR(50) NOT NULL UNIQUE,
    password     VARCHAR(255) NOT NULL,
    role         ENUM('admin', 'notary', 'assistant') NOT NULL DEFAULT 'assistant',
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE notaries (
    notary_id      INT AUTO_INCREMENT PRIMARY KEY,
    last_name      VARCHAR(50)  NOT NULL,
    first_name     VARCHAR(50)  NOT NULL,
    middle_name    VARCHAR(50),
    gender         ENUM('male','female') NOT NULL,
    license_number VARCHAR(50)  NOT NULL,
    phone          VARCHAR(30),
    email          VARCHAR(100),
    biography      TEXT,
    hire_date      DATE
) ENGINE=InnoDB;

CREATE TABLE clients (
    client_id    INT AUTO_INCREMENT PRIMARY KEY,
    last_name    VARCHAR(50)  NOT NULL,
    first_name   VARCHAR(50)  NOT NULL,
    middle_name  VARCHAR(50),
    passport_no  VARCHAR(20)  NOT NULL,
    tax_id       VARCHAR(20),
    phone        VARCHAR(30),
    email        VARCHAR(100),
    address      VARCHAR(255),
    reg_date     DATE DEFAULT (CURRENT_DATE),
    
    UNIQUE KEY uk_clients_passport (passport_no)
) ENGINE=InnoDB;

CREATE INDEX idx_clients_lastname ON clients(last_name);

CREATE TABLE service_types (
    service_id    INT AUTO_INCREMENT PRIMARY KEY,
    service_name  VARCHAR(150) NOT NULL,
    description   VARCHAR(255),
    base_fee      DECIMAL(10,2) NOT NULL CHECK (base_fee >= 0) 
) ENGINE=InnoDB;

CREATE TABLE documents (
    document_id   INT AUTO_INCREMENT PRIMARY KEY,
    client_id     INT NOT NULL,
    doc_type      VARCHAR(100) NOT NULL,
    doc_number    VARCHAR(50),
    issue_date    DATE,
    description   VARCHAR(255),

    CONSTRAINT fk_documents_client
      FOREIGN KEY (client_id) REFERENCES clients(client_id)
      ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE appointments (
    appointment_id INT AUTO_INCREMENT PRIMARY KEY,
    client_id      INT NOT NULL,
    notary_id      INT NOT NULL,
    service_id     INT NOT NULL,
    appointment_dt DATETIME NOT NULL,
    status         ENUM('new','in_progress','done','canceled') NOT NULL DEFAULT 'new',
    notes          VARCHAR(255),

    CONSTRAINT fk_appointments_client
      FOREIGN KEY (client_id) REFERENCES clients(client_id)
      ON DELETE RESTRICT ON UPDATE CASCADE,

    CONSTRAINT fk_appointments_notary
      FOREIGN KEY (notary_id) REFERENCES notaries(notary_id)
      ON DELETE RESTRICT ON UPDATE CASCADE,

    CONSTRAINT fk_appointments_service
      FOREIGN KEY (service_id) REFERENCES service_types(service_id)
      ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE notarial_acts (
    act_id         INT AUTO_INCREMENT PRIMARY KEY,
    appointment_id INT NOT NULL,
    act_number     VARCHAR(50) NOT NULL,
    act_date       DATE        NOT NULL,
    total_amount   DECIMAL(10,2) NOT NULL CHECK (total_amount >= 0),
    remarks        VARCHAR(255),

    CONSTRAINT fk_acts_appointment
      FOREIGN KEY (appointment_id) REFERENCES appointments(appointment_id)
      ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE payments (
    payment_id   INT AUTO_INCREMENT PRIMARY KEY,
    act_id       INT NOT NULL,
    payment_date DATE NOT NULL,
    amount       DECIMAL(10,2) NOT NULL CHECK (amount >= 0),
    method       ENUM('cash','card','bank_transfer') NOT NULL,
    status       ENUM('pending','completed','canceled') NOT NULL DEFAULT 'completed',

    CONSTRAINT fk_payments_act
      FOREIGN KEY (act_id) REFERENCES notarial_acts(act_id)
      ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE OR REPLACE VIEW view_appointments_full AS
SELECT 
    a.appointment_id,
    a.appointment_dt,
    a.status,
    CONCAT(c.last_name, ' ', c.first_name) AS client_name,
    c.phone AS client_phone,
    CONCAT(n.last_name, ' ', n.first_name) AS notary_name,
    s.service_name,
    s.base_fee
FROM appointments a
JOIN clients c ON a.client_id = c.client_id
JOIN notaries n ON a.notary_id = n.notary_id
JOIN service_types s ON a.service_id = s.service_id;

