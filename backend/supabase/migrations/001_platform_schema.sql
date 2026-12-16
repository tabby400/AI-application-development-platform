--- platform schema 

create schema if not exists platform;

-- USERS TABLE
create table platform.users (
  id uuid primary key default gen_random_uuid(),
  email text unique not null,
  plan text not null default 'FREE',
  stripe_customer_id text,
  created_at timestamptz not null default now()
);

-- PROJECTS TABLE
create table platform.projects (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null,
  name text not null,
  domain text,
  created_at timestamptz not null default now()
);

-- SUBSCRIPTIONS TABLE
create table platform.subscriptions (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null,
  plan text not null,
  stripe_sub_id text,
  status text not null,
  created_at timestamptz not null default now()
);

--  these are indexes for improving performance when scaling
create index idx_projects_user_id on platform.projects(user_id);
create index idx_subscriptions_user_id on platform.subscriptions(user_id);