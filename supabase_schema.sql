-- ─────────────────────────────────────────────────────────────────
--  Prime Petroleum – Supabase Database Schema
--  Run this in: Supabase Dashboard → SQL Editor → New Query
-- ─────────────────────────────────────────────────────────────────

-- USERS
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email TEXT UNIQUE NOT NULL,
    hashed_password TEXT NOT NULL,
    full_name TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'engineer',  -- engineer | manager | student | investor
    avatar_url TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- COMPANIES (Business directory)
CREATE TABLE IF NOT EXISTS companies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    company_name TEXT NOT NULL,
    sector TEXT NOT NULL,
    country TEXT NOT NULL,
    description TEXT,
    contact_email TEXT NOT NULL,
    website TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- CHAT HISTORY (optional – for storing conversations)
CREATE TABLE IF NOT EXISTS chat_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    mode TEXT NOT NULL,          -- 'education' or 'business'
    role TEXT NOT NULL,          -- 'user' or 'assistant'
    content TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- SIMULATION RUNS (save user simulations)
CREATE TABLE IF NOT EXISTS simulation_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    params JSONB NOT NULL,
    result JSONB NOT NULL,
    name TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ROW LEVEL SECURITY
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE companies ENABLE ROW LEVEL SECURITY;
ALTER TABLE chat_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE simulation_runs ENABLE ROW LEVEL SECURITY;

-- Policies: users can only see their own data
CREATE POLICY "Users: own data" ON users FOR ALL USING (id = auth.uid());
CREATE POLICY "Companies: public read" ON companies FOR SELECT USING (true);
CREATE POLICY "Companies: own write" ON companies FOR INSERT WITH CHECK (user_id = auth.uid());
CREATE POLICY "Chat: own data" ON chat_history FOR ALL USING (user_id = auth.uid());
CREATE POLICY "Simulations: own data" ON simulation_runs FOR ALL USING (user_id = auth.uid());
