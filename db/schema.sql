drop table if exists users CASCADE; 
drop table if exists transactions CASCADE;
drop table if exists categories CASCADE; 

create table users(
    id bigint generated always as identity primary key,
    email text not null, 
    password_hash text not null, 
    created_at timestamptz not null DEFAULT now(), 
    constraint valid_email check (length(btrim(email)) > 0),
    constraint valid_pswd check (length(password_hash) > 0)
);

create unique index users_email ON users (lower(email));

create table categories(
    id bigint generated always as identity primary key,
    user_id bigint not null references users(id) on delete cascade,
    name text not null,
    type text not null,
    created_at timestamptz not null default now(),
    constraint categories_name_not_blank check (length(btrim(name)) > 0),
    constraint categories_type_valid check (type in ('income', 'expense')),
    constraint categories_user_name_type_key unique (user_id, name, type),
    constraint categories_id_user_type_key unique (id, user_id, type)
);

create table transactions(
    id bigint generated always as identity primary key,
    user_id bigint not null references users(id) on delete cascade,
    category_id bigint not null,
    title text not null,
    amount numeric(12,2) not null,
    type text not null,
    transaction_date date not null,
    created_at timestamptz not null default now(),
    constraint transactions_title_not_blank check (length(btrim(title)) > 0),
    constraint transactions_amount_positive check (amount > 0),
    constraint transactions_type_valid check (type in ('income', 'expense')),
    constraint transactions_category_fk foreign key (category_id, user_id, type)
        references categories(id, user_id, type)
);

create index transactions_user_date_idx
    on transactions(user_id, transaction_date desc, id desc);