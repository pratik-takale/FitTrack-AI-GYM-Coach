--
-- PostgreSQL database dump
--

\restrict phfcA0gYX7lvZ6GzMqsjzhauYz1Sa2VOmd2t75hfRsdkieGQZ4cu2hIpVm0GchB

-- Dumped from database version 16.16
-- Dumped by pg_dump version 16.16

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: alembic_version; Type: TABLE; Schema: public; Owner: fittrack_user
--

CREATE TABLE public.alembic_version (
    version_num character varying(32) NOT NULL
);


ALTER TABLE public.alembic_version OWNER TO fittrack_user;

--
-- Name: auth_sessions; Type: TABLE; Schema: public; Owner: fittrack_user
--

CREATE TABLE public.auth_sessions (
    id uuid NOT NULL,
    user_id integer NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    expires_at timestamp with time zone NOT NULL,
    revoked_at timestamp with time zone
);


ALTER TABLE public.auth_sessions OWNER TO fittrack_user;

--
-- Name: coach_feedback; Type: TABLE; Schema: public; Owner: fittrack_user
--

CREATE TABLE public.coach_feedback (
    id integer NOT NULL,
    session_id integer NOT NULL,
    event character varying(100) NOT NULL,
    feedback text NOT NULL,
    model_name character varying(100),
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.coach_feedback OWNER TO fittrack_user;

--
-- Name: coach_feedback_id_seq; Type: SEQUENCE; Schema: public; Owner: fittrack_user
--

CREATE SEQUENCE public.coach_feedback_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.coach_feedback_id_seq OWNER TO fittrack_user;

--
-- Name: coach_feedback_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: fittrack_user
--

ALTER SEQUENCE public.coach_feedback_id_seq OWNED BY public.coach_feedback.id;


--
-- Name: exercises; Type: TABLE; Schema: public; Owner: fittrack_user
--

CREATE TABLE public.exercises (
    id integer NOT NULL,
    name character varying(100) NOT NULL,
    slug character varying(100) NOT NULL,
    category character varying(50) NOT NULL,
    difficulty character varying(30) NOT NULL,
    description text,
    is_active boolean NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.exercises OWNER TO fittrack_user;

--
-- Name: exercises_id_seq; Type: SEQUENCE; Schema: public; Owner: fittrack_user
--

CREATE SEQUENCE public.exercises_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.exercises_id_seq OWNER TO fittrack_user;

--
-- Name: exercises_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: fittrack_user
--

ALTER SEQUENCE public.exercises_id_seq OWNED BY public.exercises.id;


--
-- Name: form_events; Type: TABLE; Schema: public; Owner: fittrack_user
--

CREATE TABLE public.form_events (
    id integer NOT NULL,
    set_id integer NOT NULL,
    issue_type character varying(100) NOT NULL,
    description text NOT NULL,
    metrics json,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.form_events OWNER TO fittrack_user;

--
-- Name: form_events_id_seq; Type: SEQUENCE; Schema: public; Owner: fittrack_user
--

CREATE SEQUENCE public.form_events_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.form_events_id_seq OWNER TO fittrack_user;

--
-- Name: form_events_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: fittrack_user
--

ALTER SEQUENCE public.form_events_id_seq OWNED BY public.form_events.id;


--
-- Name: refresh_tokens; Type: TABLE; Schema: public; Owner: fittrack_user
--

CREATE TABLE public.refresh_tokens (
    id uuid NOT NULL,
    session_id uuid NOT NULL,
    token_hash character varying(64) NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    used_at timestamp with time zone
);


ALTER TABLE public.refresh_tokens OWNER TO fittrack_user;

--
-- Name: users; Type: TABLE; Schema: public; Owner: fittrack_user
--

CREATE TABLE public.users (
    id integer NOT NULL,
    username character varying(50) NOT NULL,
    email character varying(255) NOT NULL,
    password_hash character varying(255) NOT NULL,
    is_active boolean NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.users OWNER TO fittrack_user;

--
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: fittrack_user
--

CREATE SEQUENCE public.users_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.users_id_seq OWNER TO fittrack_user;

--
-- Name: users_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: fittrack_user
--

ALTER SEQUENCE public.users_id_seq OWNED BY public.users.id;


--
-- Name: workout_sessions; Type: TABLE; Schema: public; Owner: fittrack_user
--

CREATE TABLE public.workout_sessions (
    id integer NOT NULL,
    user_id integer NOT NULL,
    status character varying(20) NOT NULL,
    started_at timestamp with time zone DEFAULT now() NOT NULL,
    completed_at timestamp with time zone,
    CONSTRAINT ck_workout_session_status CHECK (((status)::text = ANY ((ARRAY['active'::character varying, 'completed'::character varying, 'cancelled'::character varying])::text[])))
);


ALTER TABLE public.workout_sessions OWNER TO fittrack_user;

--
-- Name: workout_sessions_id_seq; Type: SEQUENCE; Schema: public; Owner: fittrack_user
--

CREATE SEQUENCE public.workout_sessions_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.workout_sessions_id_seq OWNER TO fittrack_user;

--
-- Name: workout_sessions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: fittrack_user
--

ALTER SEQUENCE public.workout_sessions_id_seq OWNED BY public.workout_sessions.id;


--
-- Name: workout_sets; Type: TABLE; Schema: public; Owner: fittrack_user
--

CREATE TABLE public.workout_sets (
    id integer NOT NULL,
    session_id integer NOT NULL,
    exercise_id integer NOT NULL,
    set_number integer NOT NULL,
    target_reps integer NOT NULL,
    completed_reps integer NOT NULL,
    duration_seconds double precision NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT workout_sets_completed_reps_check CHECK ((completed_reps >= 0)),
    CONSTRAINT workout_sets_duration_seconds_check CHECK ((duration_seconds >= (0)::double precision)),
    CONSTRAINT workout_sets_set_number_check CHECK ((set_number > 0)),
    CONSTRAINT workout_sets_target_reps_check CHECK ((target_reps > 0))
);


ALTER TABLE public.workout_sets OWNER TO fittrack_user;

--
-- Name: workout_sets_id_seq; Type: SEQUENCE; Schema: public; Owner: fittrack_user
--

CREATE SEQUENCE public.workout_sets_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.workout_sets_id_seq OWNER TO fittrack_user;

--
-- Name: workout_sets_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: fittrack_user
--

ALTER SEQUENCE public.workout_sets_id_seq OWNED BY public.workout_sets.id;


--
-- Name: coach_feedback id; Type: DEFAULT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.coach_feedback ALTER COLUMN id SET DEFAULT nextval('public.coach_feedback_id_seq'::regclass);


--
-- Name: exercises id; Type: DEFAULT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.exercises ALTER COLUMN id SET DEFAULT nextval('public.exercises_id_seq'::regclass);


--
-- Name: form_events id; Type: DEFAULT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.form_events ALTER COLUMN id SET DEFAULT nextval('public.form_events_id_seq'::regclass);


--
-- Name: users id; Type: DEFAULT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);


--
-- Name: workout_sessions id; Type: DEFAULT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.workout_sessions ALTER COLUMN id SET DEFAULT nextval('public.workout_sessions_id_seq'::regclass);


--
-- Name: workout_sets id; Type: DEFAULT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.workout_sets ALTER COLUMN id SET DEFAULT nextval('public.workout_sets_id_seq'::regclass);


--
-- Data for Name: alembic_version; Type: TABLE DATA; Schema: public; Owner: fittrack_user
--

COPY public.alembic_version (version_num) FROM stdin;
c3f953e354e3
\.


--
-- Data for Name: auth_sessions; Type: TABLE DATA; Schema: public; Owner: fittrack_user
--

COPY public.auth_sessions (id, user_id, created_at, expires_at, revoked_at) FROM stdin;
e69596a7-e101-4214-961a-12fa402ea4d5	2	2027-01-01 11:49:43.061385+00	2027-01-08 11:49:43.168074+00	\N
\.


--
-- Data for Name: coach_feedback; Type: TABLE DATA; Schema: public; Owner: fittrack_user
--

COPY public.coach_feedback (id, session_id, event, feedback, model_name, created_at) FROM stdin;
\.


--
-- Data for Name: exercises; Type: TABLE DATA; Schema: public; Owner: fittrack_user
--

COPY public.exercises (id, name, slug, category, difficulty, description, is_active, created_at) FROM stdin;
1	Squats	squat	Lower Body	Beginner	Lower body strength exercise.	t	2026-12-31 11:45:20.285785+00
2	Push-ups	pushup	Upper Body	Beginner	Bodyweight upper body exercise.	t	2026-12-31 11:45:20.285785+00
3	Biceps Curls (Dumbbell)	biceps_curl	Arms	Beginner	Dumbbell biceps exercise.	t	2026-12-31 11:45:20.285785+00
4	Shoulder Press	shoulder_press	Shoulders	Intermediate	Overhead pressing exercise.	t	2026-12-31 11:45:20.285785+00
5	Lunges	lunges	Lower Body	Intermediate	Unilateral lower body exercise.	t	2026-12-31 11:45:20.285785+00
\.


--
-- Data for Name: form_events; Type: TABLE DATA; Schema: public; Owner: fittrack_user
--

COPY public.form_events (id, set_id, issue_type, description, metrics, created_at) FROM stdin;
\.


--
-- Data for Name: refresh_tokens; Type: TABLE DATA; Schema: public; Owner: fittrack_user
--

COPY public.refresh_tokens (id, session_id, token_hash, created_at, used_at) FROM stdin;
cd3f5f89-ec4c-42e8-ba4e-e74ff8ffa8bd	e69596a7-e101-4214-961a-12fa402ea4d5	55d1624185d566d3ec17f19885d0f2587068727b91bdfbda0595beda1ea28026	2027-01-01 11:49:43.061385+00	\N
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: fittrack_user
--

COPY public.users (id, username, email, password_hash, is_active, created_at) FROM stdin;
1	pratik	pratik@example.com	$argon2id$v=19$m=65536,t=3,p=4$/JChjvmwFyopAvMlkG2TwQ$DzzF3BhEfmA36aTxhwLKeWYgKVsF3WlLq1WOwiNktmw	t	2027-01-01 05:33:47.975309+00
2	fittrack_demo	fittrack@example.com	$argon2id$v=19$m=65536,t=3,p=4$R0V+smY2S3zqPdBMr5/ptw$/DH3VRsg8Uyk1Yf29ngRcYhpYcWBCXlhKTIMbNTyjpA	t	2027-01-01 11:45:45.43675+00
\.


--
-- Data for Name: workout_sessions; Type: TABLE DATA; Schema: public; Owner: fittrack_user
--

COPY public.workout_sessions (id, user_id, status, started_at, completed_at) FROM stdin;
\.


--
-- Data for Name: workout_sets; Type: TABLE DATA; Schema: public; Owner: fittrack_user
--

COPY public.workout_sets (id, session_id, exercise_id, set_number, target_reps, completed_reps, duration_seconds, created_at) FROM stdin;
\.


--
-- Name: coach_feedback_id_seq; Type: SEQUENCE SET; Schema: public; Owner: fittrack_user
--

SELECT pg_catalog.setval('public.coach_feedback_id_seq', 1, false);


--
-- Name: exercises_id_seq; Type: SEQUENCE SET; Schema: public; Owner: fittrack_user
--

SELECT pg_catalog.setval('public.exercises_id_seq', 15, true);


--
-- Name: form_events_id_seq; Type: SEQUENCE SET; Schema: public; Owner: fittrack_user
--

SELECT pg_catalog.setval('public.form_events_id_seq', 1, false);


--
-- Name: users_id_seq; Type: SEQUENCE SET; Schema: public; Owner: fittrack_user
--

SELECT pg_catalog.setval('public.users_id_seq', 2, true);


--
-- Name: workout_sessions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: fittrack_user
--

SELECT pg_catalog.setval('public.workout_sessions_id_seq', 1, false);


--
-- Name: workout_sets_id_seq; Type: SEQUENCE SET; Schema: public; Owner: fittrack_user
--

SELECT pg_catalog.setval('public.workout_sets_id_seq', 1, false);


--
-- Name: alembic_version alembic_version_pkc; Type: CONSTRAINT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.alembic_version
    ADD CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num);


--
-- Name: auth_sessions auth_sessions_pkey; Type: CONSTRAINT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.auth_sessions
    ADD CONSTRAINT auth_sessions_pkey PRIMARY KEY (id);


--
-- Name: coach_feedback coach_feedback_pkey; Type: CONSTRAINT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.coach_feedback
    ADD CONSTRAINT coach_feedback_pkey PRIMARY KEY (id);


--
-- Name: exercises exercises_pkey; Type: CONSTRAINT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.exercises
    ADD CONSTRAINT exercises_pkey PRIMARY KEY (id);


--
-- Name: exercises exercises_slug_key; Type: CONSTRAINT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.exercises
    ADD CONSTRAINT exercises_slug_key UNIQUE (slug);


--
-- Name: form_events form_events_pkey; Type: CONSTRAINT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.form_events
    ADD CONSTRAINT form_events_pkey PRIMARY KEY (id);


--
-- Name: refresh_tokens refresh_tokens_pkey; Type: CONSTRAINT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.refresh_tokens
    ADD CONSTRAINT refresh_tokens_pkey PRIMARY KEY (id);


--
-- Name: refresh_tokens refresh_tokens_token_hash_key; Type: CONSTRAINT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.refresh_tokens
    ADD CONSTRAINT refresh_tokens_token_hash_key UNIQUE (token_hash);


--
-- Name: workout_sets uq_workout_exercise_set; Type: CONSTRAINT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.workout_sets
    ADD CONSTRAINT uq_workout_exercise_set UNIQUE (session_id, exercise_id, set_number);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: workout_sessions workout_sessions_pkey; Type: CONSTRAINT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.workout_sessions
    ADD CONSTRAINT workout_sessions_pkey PRIMARY KEY (id);


--
-- Name: workout_sets workout_sets_pkey; Type: CONSTRAINT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.workout_sets
    ADD CONSTRAINT workout_sets_pkey PRIMARY KEY (id);


--
-- Name: ix_auth_sessions_user_id; Type: INDEX; Schema: public; Owner: fittrack_user
--

CREATE INDEX ix_auth_sessions_user_id ON public.auth_sessions USING btree (user_id);


--
-- Name: ix_coach_feedback_session_id; Type: INDEX; Schema: public; Owner: fittrack_user
--

CREATE INDEX ix_coach_feedback_session_id ON public.coach_feedback USING btree (session_id);


--
-- Name: ix_exercises_name; Type: INDEX; Schema: public; Owner: fittrack_user
--

CREATE UNIQUE INDEX ix_exercises_name ON public.exercises USING btree (name);


--
-- Name: ix_form_events_set_id; Type: INDEX; Schema: public; Owner: fittrack_user
--

CREATE INDEX ix_form_events_set_id ON public.form_events USING btree (set_id);


--
-- Name: ix_refresh_tokens_session_id; Type: INDEX; Schema: public; Owner: fittrack_user
--

CREATE INDEX ix_refresh_tokens_session_id ON public.refresh_tokens USING btree (session_id);


--
-- Name: ix_users_email; Type: INDEX; Schema: public; Owner: fittrack_user
--

CREATE UNIQUE INDEX ix_users_email ON public.users USING btree (email);


--
-- Name: ix_users_username; Type: INDEX; Schema: public; Owner: fittrack_user
--

CREATE UNIQUE INDEX ix_users_username ON public.users USING btree (username);


--
-- Name: ix_workout_sessions_user_id; Type: INDEX; Schema: public; Owner: fittrack_user
--

CREATE INDEX ix_workout_sessions_user_id ON public.workout_sessions USING btree (user_id);


--
-- Name: ix_workout_sets_exercise_id; Type: INDEX; Schema: public; Owner: fittrack_user
--

CREATE INDEX ix_workout_sets_exercise_id ON public.workout_sets USING btree (exercise_id);


--
-- Name: ix_workout_sets_session_id; Type: INDEX; Schema: public; Owner: fittrack_user
--

CREATE INDEX ix_workout_sets_session_id ON public.workout_sets USING btree (session_id);


--
-- Name: auth_sessions auth_sessions_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.auth_sessions
    ADD CONSTRAINT auth_sessions_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: coach_feedback coach_feedback_session_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.coach_feedback
    ADD CONSTRAINT coach_feedback_session_id_fkey FOREIGN KEY (session_id) REFERENCES public.workout_sessions(id);


--
-- Name: form_events form_events_set_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.form_events
    ADD CONSTRAINT form_events_set_id_fkey FOREIGN KEY (set_id) REFERENCES public.workout_sets(id);


--
-- Name: refresh_tokens refresh_tokens_session_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.refresh_tokens
    ADD CONSTRAINT refresh_tokens_session_id_fkey FOREIGN KEY (session_id) REFERENCES public.auth_sessions(id) ON DELETE CASCADE;


--
-- Name: workout_sessions workout_sessions_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.workout_sessions
    ADD CONSTRAINT workout_sessions_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- Name: workout_sets workout_sets_exercise_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.workout_sets
    ADD CONSTRAINT workout_sets_exercise_id_fkey FOREIGN KEY (exercise_id) REFERENCES public.exercises(id);


--
-- Name: workout_sets workout_sets_session_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: fittrack_user
--

ALTER TABLE ONLY public.workout_sets
    ADD CONSTRAINT workout_sets_session_id_fkey FOREIGN KEY (session_id) REFERENCES public.workout_sessions(id);


--
-- PostgreSQL database dump complete
--

\unrestrict phfcA0gYX7lvZ6GzMqsjzhauYz1Sa2VOmd2t75hfRsdkieGQZ4cu2hIpVm0GchB

