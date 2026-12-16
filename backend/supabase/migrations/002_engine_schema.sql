--- engine schema

create schema if not exists engine;

-- the builds
create table engine.builds (
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null,
  status text not null default 'queued',
  build_spec jsonb,
  created_at timestamptz not null default now(),
  completed_at timestamptz
);

alter table engine.builds
add constraint builds_status_check
check (status in ('queued', 'running', 'complete', 'failed'));

create index idx_builds_project_id on engine.builds(project_id);

--- build_specs
create table engine.build_specs (
  id uuid primary key default gen_random_uuid(),
  build_id uuid not null,
  spec_json jsonb not null,
  version text not null default 'v1',
  created_at timestamptz not null default now()
);

--- the agent runs
create table engine.agent_runs (
  id uuid primary key default gen_random_uuid(),
  build_id uuid not null,
  agent text not null,
  status text not null,
  started_at timestamptz,
  completed_at timestamptz,
  error text
);

create index idx_agent_runs_build_id on engine.agent_runs(build_id);

--- deployment part
create table engine.deployments (
  id uuid primary key default gen_random_uuid(),
  build_id uuid not null,
  url text,
  subdomain text,
  status text not null default 'pending',
  deployed_at timestamptz
);

--- versions (history)
create table engine.versions (
  id uuid primary key default gen_random_uuid(),
  build_id uuid not null,
  version_num int not null,
  artifact_url text not null,
  created_at timestamptz not null default now()
);

create index idx_versions_build_id on engine.versions(build_id);

--- security scores OWASP
create table engine.security_scores (
  id uuid primary key default gen_random_uuid(),
  build_id uuid not null,
  score int not null,
  checks_passed jsonb,
  checks_failed jsonb,
  created_at timestamptz not null default now()
);