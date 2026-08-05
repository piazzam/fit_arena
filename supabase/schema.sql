-- Fit Arena: schema iniziale (focus allenamento/coaching, non sport generico).
-- Da eseguire nell'SQL editor del progetto Supabase.

create extension if not exists "pgcrypto";

create table if not exists models (
  id uuid primary key default gen_random_uuid(),
  slug text unique not null,
  display_name text not null,
  provider text not null,          -- 'huggingface' | 'openai' | 'anthropic'
  model_ref text not null,         -- id specifico del provider (es. org/model su HF)
  active boolean not null default true,
  created_at timestamptz default now()
);

create table if not exists ratings (
  id uuid primary key default gen_random_uuid(),
  model_id uuid references models(id) on delete cascade,
  scope text not null,             -- 'global' oppure area di allenamento, es. 'Forza'
  category text not null default 'quality',  -- 'quality' (esercizi/struttura) | 'tone' (stile del testo)
  elo float not null default 1500,
  games_played int not null default 0,
  wins int not null default 0,
  losses int not null default 0,
  ties int not null default 0,
  updated_at timestamptz default now(),
  unique (model_id, scope, category)
);

create table if not exists matches (
  id uuid primary key default gen_random_uuid(),
  created_at timestamptz default now(),
  prompt text not null,
  training_tags text[] not null,
  model_a_id uuid references models(id),
  model_b_id uuid references models(id),
  response_a text,
  response_b text,
  response_a_truncated boolean not null default false,
  response_b_truncated boolean not null default false,
  winner_quality text check (winner_quality in ('a', 'b', 'tie')),
  winner_tone text check (winner_tone in ('a', 'b', 'tie')),
  elo_deltas jsonb
);

-- Migrazione: se la tabella `matches` esiste già dalla versione "sport generico"
-- con la colonna `sport_tags`, rinominala invece di ricrearla.
do $$
begin
  if exists (
    select 1 from information_schema.columns
    where table_name = 'matches' and column_name = 'sport_tags'
  ) then
    alter table matches rename column sport_tags to training_tags;
  end if;
end $$;

-- Migrazione: aggiunge le colonne di troncamento se la tabella esisteva già senza.
alter table matches add column if not exists response_a_truncated boolean not null default false;
alter table matches add column if not exists response_b_truncated boolean not null default false;

-- Migrazione: split del voto in due categorie (qualità allenamento / tono).
-- Se esiste ancora la vecchia colonna `winner` unica, il suo valore diventa il voto "quality"
-- (era l'unico voto raccolto finora) e si aggiunge `winner_tone` vuota per i match precedenti.
do $$
begin
  if exists (select 1 from information_schema.columns where table_name = 'matches' and column_name = 'winner')
     and not exists (select 1 from information_schema.columns where table_name = 'matches' and column_name = 'winner_quality') then
    alter table matches rename column winner to winner_quality;
  end if;
end $$;
alter table matches add column if not exists winner_tone text check (winner_tone in ('a', 'b', 'tie'));

-- Migrazione: ratings passa da una riga per (model_id, scope) a una per (model_id, scope, category).
-- I rating già esistenti vengono considerati voti di categoria 'quality' (default della colonna).
alter table ratings add column if not exists category text not null default 'quality';
alter table ratings drop constraint if exists ratings_model_id_scope_key;
do $$
begin
  if not exists (select 1 from pg_constraint where conname = 'ratings_model_id_scope_category_key') then
    alter table ratings add constraint ratings_model_id_scope_category_key unique (model_id, scope, category);
  end if;
end $$;

-- Seed dei modelli HuggingFace gratuiti di partenza (via HF Inference Providers router).
insert into models (slug, display_name, provider, model_ref) values
  ('llama-3.1-8b-instruct',  'Llama 3.1 8B Instruct',   'huggingface', 'meta-llama/Llama-3.1-8B-Instruct'),
  ('llama-3.3-70b-instruct', 'Llama 3.3 70B Instruct',  'huggingface', 'meta-llama/Llama-3.3-70B-Instruct'),
  ('llama-3-8b-instruct',    'Llama 3 8B Instruct',     'huggingface', 'meta-llama/Meta-Llama-3-8B-Instruct'),
  ('qwen2.5-7b-instruct',    'Qwen2.5 7B Instruct',     'huggingface', 'Qwen/Qwen2.5-7B-Instruct'),
  ('qwen2.5-72b-instruct',   'Qwen2.5 72B Instruct',    'huggingface', 'Qwen/Qwen2.5-72B-Instruct'),
  ('gemma-2-9b-it',          'Gemma 2 9B IT',           'huggingface', 'google/gemma-2-9b-it'),
  ('deepseek-v3',            'DeepSeek V3',             'huggingface', 'deepseek-ai/DeepSeek-V3'),
  ('zephyr-7b-beta',         'Zephyr 7B Beta',          'huggingface', 'HuggingFaceH4/zephyr-7b-beta')
on conflict (slug) do nothing;

-- Policy RLS: l'app usa la anon key e non ha autenticazione (uso anonimo, MVP).
-- Se in futuro si aggiunge Supabase Auth, andranno ristrette (es. insert solo a utenti autenticati).
alter table models enable row level security;
alter table ratings enable row level security;
alter table matches enable row level security;

create policy "models: lettura pubblica" on models for select using (true);

create policy "ratings: lettura pubblica" on ratings for select using (true);
create policy "ratings: insert pubblico" on ratings for insert with check (true);
create policy "ratings: update pubblico" on ratings for update using (true);

create policy "matches: lettura pubblica" on matches for select using (true);
create policy "matches: insert pubblico" on matches for insert with check (true);
