-- Create test database if it doesn't exist
CREATE DATABASE IF NOT EXISTS bolodb_test CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Grant all privileges on both databases to cakeuser
GRANT ALL PRIVILEGES ON bolodb.* TO 'cakeuser'@'%';
GRANT ALL PRIVILEGES ON bolodb_test.* TO 'cakeuser'@'%';
FLUSH PRIVILEGES;
