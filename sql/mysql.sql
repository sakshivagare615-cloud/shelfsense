CREATE DATABASE IF NOT EXISTS retail_inventory_db;
USE retail_inventory_db;
CREATE TABLE products(product_id VARCHAR(20) PRIMARY KEY, product VARCHAR(200), category VARCHAR(50));
CREATE TABLE sales(date DATE, store VARCHAR(60), customer_id VARCHAR(20), product_id VARCHAR(20), qty INT, price DECIMAL(10,2), cost DECIMAL(10,2), FOREIGN KEY(product_id) REFERENCES products(product_id), INDEX(date));
CREATE TABLE inventory(product_id VARCHAR(20) PRIMARY KEY, stock INT, lead_days INT, supplier VARCHAR(30), cost DECIMAL(10,2));
-- Import data/processed/*.csv with Workbench's Table Data Import Wizard: products first.
