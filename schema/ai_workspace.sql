CREATE SCHEMA IF NOT EXISTS ai_workspace;
SET LOCAL search_path = ai_workspace;

CREATE TABLE IF NOT EXISTS users (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username text UNIQUE NOT NULL,
    display_name text NOT NULL,
    department text NOT NULL DEFAULT '',
    role text NOT NULL DEFAULT 'user' CHECK (role IN ('admin','user')),
    password_hash text NOT NULL,
    enabled boolean NOT NULL DEFAULT true,
    last_login timestamptz,
    failed_attempts integer NOT NULL DEFAULT 0,
    locked_until timestamptz
);

CREATE TABLE IF NOT EXISTS sessions (
    token_hash text PRIMARY KEY,
    user_id bigint NOT NULL REFERENCES users(id),
    expires_at timestamptz NOT NULL
);
CREATE INDEX IF NOT EXISTS sessions_user ON sessions(user_id);

CREATE TABLE IF NOT EXISTS conversations (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id bigint NOT NULL REFERENCES users(id),
    title text NOT NULL,
    updated_at timestamptz NOT NULL DEFAULT now(),
    deleted_at timestamptz
);
CREATE INDEX IF NOT EXISTS conversation_history ON conversations(user_id,updated_at DESC) WHERE deleted_at IS NULL;

CREATE TABLE IF NOT EXISTS agent_runs (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id bigint NOT NULL REFERENCES users(id),
    conversation_id bigint REFERENCES conversations(id),
    capability text NOT NULL,
    status text NOT NULL DEFAULT 'running',
    started_at timestamptz NOT NULL DEFAULT now(),
    elapsed_ms integer,
    steps jsonb NOT NULL DEFAULT '[]',
    report_id bigint
);
CREATE INDEX IF NOT EXISTS user_runs ON agent_runs(user_id,started_at DESC);
CREATE INDEX IF NOT EXISTS conversation_runs ON agent_runs(conversation_id,id);

CREATE TABLE IF NOT EXISTS messages (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id bigint NOT NULL REFERENCES agent_runs(id),
    role text NOT NULL CHECK (role IN ('user','assistant')),
    content text NOT NULL,
    payload jsonb NOT NULL DEFAULT '{}',
    UNIQUE(run_id,role)
);
