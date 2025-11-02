-- Lab Portal Database Initialization Script
-- Run this after creating the database

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Create indexes for performance (will be created by SQLAlchemy, but listed here for reference)
-- Note: SQLAlchemy will handle table creation, this is for additional setup

-- Create custom functions for common operations
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- This trigger will be applied to tables after SQLAlchemy creates them
-- You can run these manually or create them via migrations

/*
Example trigger creation (run after tables exist):

CREATE TRIGGER update_samples_updated_at 
    BEFORE UPDATE ON samples 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_reports_updated_at 
    BEFORE UPDATE ON reports 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_customers_updated_at 
    BEFORE UPDATE ON customers 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_vendors_updated_at 
    BEFORE UPDATE ON vendors 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_lab_users_updated_at 
    BEFORE UPDATE ON lab_users 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_notification_logs_updated_at 
    BEFORE UPDATE ON notification_logs 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();
*/

-- Create initial lab user (password: labadmin123)
-- Note: This will be created after tables exist
/*
INSERT INTO lab_users (
    user_id, email, password_hash, first_name, last_name, 
    role, status, created_at, updated_at
) VALUES (
    'lab_admin_001',
    'admin@labportal.com',
    '$2b$12$LQv3c1yqBwAKpGo3VkX9T.GfPQWKGgMaI5U5jJ5X5uOQVQVQVQVQV',  -- hashed 'labadmin123'
    'Lab',
    'Administrator', 
    'admin',
    'active',
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
) ON CONFLICT (email) DO NOTHING;
*/