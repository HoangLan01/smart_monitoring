--
-- PostgreSQL database dump
--

-- Dumped from database version 12.17 (Ubuntu 12.17-0ubuntu0.20.04.1)
-- Dumped by pg_dump version 12.17 (Ubuntu 12.17-0ubuntu0.20.04.1)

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
-- Name: OTT_Notifies; Type: TABLE; Schema: public; Owner: seacom
--

CREATE TABLE public."OTT_Notifies" (
    id integer NOT NULL,
    user_id integer,
    "timestamp" numeric(20,2),
    type character varying(140),
    body character varying(4096),
    sent boolean,
    sent_to character varying(140),
    sent_time numeric(20,2)
);


ALTER TABLE public."OTT_Notifies" OWNER TO seacom;

--
-- Name: OTT_Notifies_id_seq; Type: SEQUENCE; Schema: public; Owner: seacom
--

CREATE SEQUENCE public."OTT_Notifies_id_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public."OTT_Notifies_id_seq" OWNER TO seacom;

--
-- Name: OTT_Notifies_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: seacom
--

ALTER SEQUENCE public."OTT_Notifies_id_seq" OWNED BY public."OTT_Notifies".id;


--
-- Name: alembic_version; Type: TABLE; Schema: public; Owner: seacom
--

CREATE TABLE public.alembic_version (
    version_num character varying(32) NOT NULL
);


ALTER TABLE public.alembic_version OWNER TO seacom;

--
-- Name: authEmpty; Type: TABLE; Schema: public; Owner: seacom
--

CREATE TABLE public."authEmpty" (
    id integer NOT NULL,
    field1 character varying(50),
    field2 character varying(50)
);


ALTER TABLE public."authEmpty" OWNER TO seacom;

--
-- Name: authEmpty_id_seq; Type: SEQUENCE; Schema: public; Owner: seacom
--

CREATE SEQUENCE public."authEmpty_id_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public."authEmpty_id_seq" OWNER TO seacom;

--
-- Name: authEmpty_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: seacom
--

ALTER SEQUENCE public."authEmpty_id_seq" OWNED BY public."authEmpty".id;


--
-- Name: comments; Type: TABLE; Schema: public; Owner: seacom
--

CREATE TABLE public.comments (
    id integer NOT NULL,
    body text,
    body_html text,
    "timestamp" timestamp without time zone,
    disabled boolean,
    author_id integer,
    post_id integer
);


ALTER TABLE public.comments OWNER TO seacom;

--
-- Name: comments_id_seq; Type: SEQUENCE; Schema: public; Owner: seacom
--

CREATE SEQUENCE public.comments_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.comments_id_seq OWNER TO seacom;

--
-- Name: comments_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: seacom
--

ALTER SEQUENCE public.comments_id_seq OWNED BY public.comments.id;


--
-- Name: departments; Type: TABLE; Schema: public; Owner: seacom
--

CREATE TABLE public.departments (
    id integer NOT NULL,
    name character varying(128),
    telegram_group character varying(140)
);


ALTER TABLE public.departments OWNER TO seacom;

--
-- Name: departments_id_seq; Type: SEQUENCE; Schema: public; Owner: seacom
--

CREATE SEQUENCE public.departments_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.departments_id_seq OWNER TO seacom;

--
-- Name: departments_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: seacom
--

ALTER SEQUENCE public.departments_id_seq OWNED BY public.departments.id;


--
-- Name: emp_events; Type: TABLE; Schema: public; Owner: seacom
--

CREATE TABLE public.emp_events (
    id integer NOT NULL,
    emp_id integer,
    "timestamp" timestamp without time zone,
    event_time numeric(20,2),
    timezone integer,
    yyyy character varying(4),
    mm character varying(4),
    dd character varying(4),
    hh character varying(4),
    mo character varying(4),
    ss character varying(4),
    type character varying(80),
    device character varying(20),
    ipaddess character varying(80)
);


ALTER TABLE public.emp_events OWNER TO seacom;

--
-- Name: emp_events_id_seq; Type: SEQUENCE; Schema: public; Owner: seacom
--

CREATE SEQUENCE public.emp_events_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.emp_events_id_seq OWNER TO seacom;

--
-- Name: emp_events_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: seacom
--

ALTER SEQUENCE public.emp_events_id_seq OWNED BY public.emp_events.id;


--
-- Name: emp_records; Type: TABLE; Schema: public; Owner: seacom
--

CREATE TABLE public.emp_records (
    id integer NOT NULL,
    emp_id integer,
    emp_id_index character varying(80),
    yyyy character varying(4),
    mm character varying(4),
    dd character varying(4),
    event_start numeric(20,2),
    event_length integer,
    event_count integer,
    latest_event_time numeric(20,2),
    status character varying(80),
    latest_image character varying(200)
);


ALTER TABLE public.emp_records OWNER TO seacom;

--
-- Name: emp_records_id_seq; Type: SEQUENCE; Schema: public; Owner: seacom
--

CREATE SEQUENCE public.emp_records_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.emp_records_id_seq OWNER TO seacom;

--
-- Name: emp_records_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: seacom
--

ALTER SEQUENCE public.emp_records_id_seq OWNED BY public.emp_records.id;


--
-- Name: emp_trains; Type: TABLE; Schema: public; Owner: seacom
--

CREATE TABLE public.emp_trains (
    id integer NOT NULL,
    name character varying(140),
    trained boolean,
    in_progress boolean
);


ALTER TABLE public.emp_trains OWNER TO seacom;

--
-- Name: emp_trains_id_seq; Type: SEQUENCE; Schema: public; Owner: seacom
--

CREATE SEQUENCE public.emp_trains_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.emp_trains_id_seq OWNER TO seacom;

--
-- Name: emp_trains_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: seacom
--

ALTER SEQUENCE public.emp_trains_id_seq OWNED BY public.emp_trains.id;


--
-- Name: emp_visitor_autos; Type: TABLE; Schema: public; Owner: seacom
--

CREATE TABLE public.emp_visitor_autos (
    id integer NOT NULL,
    emp_visitor_id integer,
    yyyy character varying(4),
    mm character varying(4),
    dd character varying(4)
);


ALTER TABLE public.emp_visitor_autos OWNER TO seacom;

--
-- Name: emp_visitor_autos_id_seq; Type: SEQUENCE; Schema: public; Owner: seacom
--

CREATE SEQUENCE public.emp_visitor_autos_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.emp_visitor_autos_id_seq OWNER TO seacom;

--
-- Name: emp_visitor_autos_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: seacom
--

ALTER SEQUENCE public.emp_visitor_autos_id_seq OWNED BY public.emp_visitor_autos.id;


--
-- Name: emp_visitor_events; Type: TABLE; Schema: public; Owner: seacom
--

CREATE TABLE public.emp_visitor_events (
    id integer NOT NULL,
    emp_visitor_id integer,
    user_id integer,
    "timestamp" numeric(20,2),
    content character varying(1000),
    note character varying(1000),
    start_time character varying(20),
    end_time character varying(20)
);


ALTER TABLE public.emp_visitor_events OWNER TO seacom;

--
-- Name: emp_visitor_events_id_seq; Type: SEQUENCE; Schema: public; Owner: seacom
--

CREATE SEQUENCE public.emp_visitor_events_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.emp_visitor_events_id_seq OWNER TO seacom;

--
-- Name: emp_visitor_events_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: seacom
--

ALTER SEQUENCE public.emp_visitor_events_id_seq OWNED BY public.emp_visitor_events.id;


--
-- Name: emp_visitors; Type: TABLE; Schema: public; Owner: seacom
--

CREATE TABLE public.emp_visitors (
    id integer NOT NULL,
    name character varying(140),
    company character varying(140),
    id_card character varying(200),
    phone character varying(25),
    vip boolean
);


ALTER TABLE public.emp_visitors OWNER TO seacom;

--
-- Name: emp_visitors_id_seq; Type: SEQUENCE; Schema: public; Owner: seacom
--

CREATE SEQUENCE public.emp_visitors_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.emp_visitors_id_seq OWNER TO seacom;

--
-- Name: emp_visitors_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: seacom
--

ALTER SEQUENCE public.emp_visitors_id_seq OWNED BY public.emp_visitors.id;


--
-- Name: messages; Type: TABLE; Schema: public; Owner: seacom
--

CREATE TABLE public.messages (
    id integer NOT NULL,
    sender_id integer,
    recipient_id integer,
    body character varying(140),
    "timestamp" timestamp without time zone
);


ALTER TABLE public.messages OWNER TO seacom;

--
-- Name: messages_id_seq; Type: SEQUENCE; Schema: public; Owner: seacom
--

CREATE SEQUENCE public.messages_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.messages_id_seq OWNER TO seacom;

--
-- Name: messages_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: seacom
--

ALTER SEQUENCE public.messages_id_seq OWNED BY public.messages.id;


--
-- Name: notifications; Type: TABLE; Schema: public; Owner: seacom
--

CREATE TABLE public.notifications (
    id integer NOT NULL,
    name character varying(128),
    user_id integer,
    "timestamp" numeric(20,2),
    payload_json text
);


ALTER TABLE public.notifications OWNER TO seacom;

--
-- Name: notifications_id_seq; Type: SEQUENCE; Schema: public; Owner: seacom
--

CREATE SEQUENCE public.notifications_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.notifications_id_seq OWNER TO seacom;

--
-- Name: notifications_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: seacom
--

ALTER SEQUENCE public.notifications_id_seq OWNED BY public.notifications.id;


--
-- Name: parameters; Type: TABLE; Schema: public; Owner: seacom
--

CREATE TABLE public.parameters (
    id integer NOT NULL,
    name character varying(124),
    value character varying(248)
);


ALTER TABLE public.parameters OWNER TO seacom;

--
-- Name: parameters_id_seq; Type: SEQUENCE; Schema: public; Owner: seacom
--

CREATE SEQUENCE public.parameters_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.parameters_id_seq OWNER TO seacom;

--
-- Name: parameters_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: seacom
--

ALTER SEQUENCE public.parameters_id_seq OWNED BY public.parameters.id;


--
-- Name: posts; Type: TABLE; Schema: public; Owner: seacom
--

CREATE TABLE public.posts (
    id integer NOT NULL,
    body character varying(140),
    "timestamp" timestamp without time zone,
    user_id integer
);


ALTER TABLE public.posts OWNER TO seacom;

--
-- Name: posts_id_seq; Type: SEQUENCE; Schema: public; Owner: seacom
--

CREATE SEQUENCE public.posts_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.posts_id_seq OWNER TO seacom;

--
-- Name: posts_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: seacom
--

ALTER SEQUENCE public.posts_id_seq OWNED BY public.posts.id;


--
-- Name: roles; Type: TABLE; Schema: public; Owner: seacom
--

CREATE TABLE public.roles (
    id integer NOT NULL,
    name character varying(64),
    "default" boolean,
    permissions integer
);


ALTER TABLE public.roles OWNER TO seacom;

--
-- Name: roles_id_seq; Type: SEQUENCE; Schema: public; Owner: seacom
--

CREATE SEQUENCE public.roles_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.roles_id_seq OWNER TO seacom;

--
-- Name: roles_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: seacom
--

ALTER SEQUENCE public.roles_id_seq OWNED BY public.roles.id;


--
-- Name: users; Type: TABLE; Schema: public; Owner: seacom
--

CREATE TABLE public.users (
    id integer NOT NULL,
    username character varying(64),
    email character varying(120),
    fullname character varying(140),
    emp_code character varying(140),
    password_hash character varying(128),
    role_id integer,
    department_id integer,
    confirmed boolean,
    active boolean,
    about_me character varying(140),
    last_seen timestamp without time zone,
    last_message_read_time timestamp without time zone
);


ALTER TABLE public.users OWNER TO seacom;

--
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: seacom
--

CREATE SEQUENCE public.users_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.users_id_seq OWNER TO seacom;

--
-- Name: users_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: seacom
--

ALTER SEQUENCE public.users_id_seq OWNED BY public.users.id;


--
-- Name: OTT_Notifies id; Type: DEFAULT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public."OTT_Notifies" ALTER COLUMN id SET DEFAULT nextval('public."OTT_Notifies_id_seq"'::regclass);


--
-- Name: authEmpty id; Type: DEFAULT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public."authEmpty" ALTER COLUMN id SET DEFAULT nextval('public."authEmpty_id_seq"'::regclass);


--
-- Name: comments id; Type: DEFAULT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.comments ALTER COLUMN id SET DEFAULT nextval('public.comments_id_seq'::regclass);


--
-- Name: departments id; Type: DEFAULT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.departments ALTER COLUMN id SET DEFAULT nextval('public.departments_id_seq'::regclass);


--
-- Name: emp_events id; Type: DEFAULT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.emp_events ALTER COLUMN id SET DEFAULT nextval('public.emp_events_id_seq'::regclass);


--
-- Name: emp_records id; Type: DEFAULT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.emp_records ALTER COLUMN id SET DEFAULT nextval('public.emp_records_id_seq'::regclass);


--
-- Name: emp_trains id; Type: DEFAULT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.emp_trains ALTER COLUMN id SET DEFAULT nextval('public.emp_trains_id_seq'::regclass);


--
-- Name: emp_visitor_autos id; Type: DEFAULT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.emp_visitor_autos ALTER COLUMN id SET DEFAULT nextval('public.emp_visitor_autos_id_seq'::regclass);


--
-- Name: emp_visitor_events id; Type: DEFAULT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.emp_visitor_events ALTER COLUMN id SET DEFAULT nextval('public.emp_visitor_events_id_seq'::regclass);


--
-- Name: emp_visitors id; Type: DEFAULT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.emp_visitors ALTER COLUMN id SET DEFAULT nextval('public.emp_visitors_id_seq'::regclass);


--
-- Name: messages id; Type: DEFAULT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.messages ALTER COLUMN id SET DEFAULT nextval('public.messages_id_seq'::regclass);


--
-- Name: notifications id; Type: DEFAULT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.notifications ALTER COLUMN id SET DEFAULT nextval('public.notifications_id_seq'::regclass);


--
-- Name: parameters id; Type: DEFAULT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.parameters ALTER COLUMN id SET DEFAULT nextval('public.parameters_id_seq'::regclass);


--
-- Name: posts id; Type: DEFAULT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.posts ALTER COLUMN id SET DEFAULT nextval('public.posts_id_seq'::regclass);


--
-- Name: roles id; Type: DEFAULT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.roles ALTER COLUMN id SET DEFAULT nextval('public.roles_id_seq'::regclass);


--
-- Name: users id; Type: DEFAULT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);


--
-- Data for Name: OTT_Notifies; Type: TABLE DATA; Schema: public; Owner: seacom
--

COPY public."OTT_Notifies" (id, user_id, "timestamp", type, body, sent, sent_to, sent_time) FROM stdin;
\.


--
-- Data for Name: alembic_version; Type: TABLE DATA; Schema: public; Owner: seacom
--

COPY public.alembic_version (version_num) FROM stdin;
7a4d792082d2
\.


--
-- Data for Name: authEmpty; Type: TABLE DATA; Schema: public; Owner: seacom
--

COPY public."authEmpty" (id, field1, field2) FROM stdin;
\.


--
-- Data for Name: comments; Type: TABLE DATA; Schema: public; Owner: seacom
--

COPY public.comments (id, body, body_html, "timestamp", disabled, author_id, post_id) FROM stdin;
\.


--
-- Data for Name: departments; Type: TABLE DATA; Schema: public; Owner: seacom
--

COPY public.departments (id, name, telegram_group) FROM stdin;
1	Admin	\N
2	phongnt	\N
\.


--
-- Data for Name: emp_events; Type: TABLE DATA; Schema: public; Owner: seacom
--

COPY public.emp_events (id, emp_id, "timestamp", event_time, timezone, yyyy, mm, dd, hh, mo, ss, type, device, ipaddess) FROM stdin;
\.


--
-- Data for Name: emp_records; Type: TABLE DATA; Schema: public; Owner: seacom
--

COPY public.emp_records (id, emp_id, emp_id_index, yyyy, mm, dd, event_start, event_length, event_count, latest_event_time, status, latest_image) FROM stdin;
\.


--
-- Data for Name: emp_trains; Type: TABLE DATA; Schema: public; Owner: seacom
--

COPY public.emp_trains (id, name, trained, in_progress) FROM stdin;
\.


--
-- Data for Name: emp_visitor_autos; Type: TABLE DATA; Schema: public; Owner: seacom
--

COPY public.emp_visitor_autos (id, emp_visitor_id, yyyy, mm, dd) FROM stdin;
\.


--
-- Data for Name: emp_visitor_events; Type: TABLE DATA; Schema: public; Owner: seacom
--

COPY public.emp_visitor_events (id, emp_visitor_id, user_id, "timestamp", content, note, start_time, end_time) FROM stdin;
\.


--
-- Data for Name: emp_visitors; Type: TABLE DATA; Schema: public; Owner: seacom
--

COPY public.emp_visitors (id, name, company, id_card, phone, vip) FROM stdin;
\.


--
-- Data for Name: messages; Type: TABLE DATA; Schema: public; Owner: seacom
--

COPY public.messages (id, sender_id, recipient_id, body, "timestamp") FROM stdin;
1	1	2	ok	2023-11-24 08:28:29.379505
\.


--
-- Data for Name: notifications; Type: TABLE DATA; Schema: public; Owner: seacom
--

COPY public.notifications (id, name, user_id, "timestamp", payload_json) FROM stdin;
12	unread_message_count	6	1690812346.39	0
17	unread_message_count	8	1692947029.81	0
20	unread_message_count	10	1696244300.49	0
21	unread_message_count	3	1700624619.69	0
22	unread_message_count	2	1700814509.39	1
24	unread_message_count	11	1701102591.07	0
27	unread_message_count	1	1701596066.59	0
28	unread_message_count	12	1702732665.62	0
\.


--
-- Data for Name: parameters; Type: TABLE DATA; Schema: public; Owner: seacom
--

COPY public.parameters (id, name, value) FROM stdin;
1	vietthuan	vietthuan
6	lannh	vietthuan,lanTest
7	minhpn	vietthuan,vienduong,vietduong,osb_VTU,osb_Kyson,tancang
8	phongnt	vietthuan,vienduong,vietduong,osb_Kyson,osb_VTU,tancang
4	haivh	vietthuan,vienduong,vietduong,tancang,anthanhnam
9	anthanhnam	anthanhnam
10	ntphong	vietthuan,vienduong,vietduong,lanTest,osb_KySon,osb_VTU,tancang,anthanhnam
11	tuanpv	vietthuan,vienduong,vietduong,lanTest,osb_KySon,osb_VTU,tancang,anthanhnam
5	hienld	vietthuan,anthanhnam
2	admin	vietthuan,vienduong,vietduong,osb_Kyson,osb_VTU,tancang,anthanhnam,seacom
3	chientv	vietthuan,vienduong,vietduong,lanTest,osb_KySon,osb_VTU,tancang,anthanhnam,seacom
\.


--
-- Data for Name: posts; Type: TABLE DATA; Schema: public; Owner: seacom
--

COPY public.posts (id, body, "timestamp", user_id) FROM stdin;
\.


--
-- Data for Name: roles; Type: TABLE DATA; Schema: public; Owner: seacom
--

COPY public.roles (id, name, "default", permissions) FROM stdin;
1	User	t	7
2	Manager	f	15
3	Administrator	f	31
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: seacom
--

COPY public.users (id, username, email, fullname, emp_code, password_hash, role_id, department_id, confirmed, active, about_me, last_seen, last_message_read_time) FROM stdin;
2	phongnt	phongnt@osbholding.com	\N	\N	pbkdf2:sha256:600000$58HAWAFKr1zBRvYe$f770517561b67b41d34131996805480b06f75e5b545b8169708a71f06202d4fd	1	1	f	t	\N	2023-07-26 13:07:31.858082	\N
10	minhpn	minhpn@osbholding.com	\N	\N	pbkdf2:sha256:600000$79pboz6SP3ZG6Djq$d4dddb8f11f6e5895789f46c3eaa7700f9b6d784c07b549cace174281aeb63ff	1	1	t	t	\N	2023-10-01 17:37:33.891669	2023-10-02 10:58:20.47603
3	chientv	chientv@osbholding.com		\N	pbkdf2:sha256:600000$oP3U2UKPSqrRGJpW$478d681e8011a5b6ee9e19906efb24b52ef0047232f28147627246b372f87227	3	1	t	t		2023-07-27 10:04:09.010615	2023-11-22 03:43:39.678011
11	anthanhnam	anthanhnam@seacomcam.com	\N	\N	pbkdf2:sha256:600000$u2GN02cXNc9WrhGQ$23247722e177cb0d4b7fbcec396d1c4e2a367a49f6ea35a3b2670ca6491b3557	1	1	t	t	\N	2023-11-25 07:14:14.682288	2023-11-27 16:29:51.067239
9	lannh	lannh@seacom.net.vn	Lan	lannh	pbkdf2:sha256:600000$cCaXQBXNSiYifabV$6bf7cb846b5928573fad604d275c66185e95984c00e67e7149c2ea598fd7ae9f	1	1	t	t		2023-09-05 08:36:03.550514	\N
4	haivh	haivh@osbholding.com	\N	\N	pbkdf2:sha256:600000$ksITKVFAL9yrDE1N$bb567bd8f0588fd5d4fc0d5508c8b497f11ba7096c08969e3a2ff0525c4edfd3	1	1	t	t	\N	2023-07-27 10:24:00.682855	\N
5	noc	noc@osbholding.com	\N	\N	pbkdf2:sha256:600000$BPBO2XMVgWJlgzhz$284a6625a77b8c6b2b7b7d4a284e37329f28d670ec4d9606be856d8a196cbfc1	1	1	f	t	\N	2023-07-28 03:32:52.541723	\N
13	tuanpv	tuanpv@osbholding.com	\N	\N	pbkdf2:sha256:600000$k7du9vp3AMRaxMdn$290ceefb7d6acde218eb8f4383102f2b0d1c095453c7926964787410fbeafa5a	1	1	t	t	\N	2023-11-30 02:14:41.35022	\N
6	vietthuan	vietthuan@seacomcam.com	\N	\N	pbkdf2:sha256:600000$0ppteNsQqEo2VZnJ$d9d05a13feb4a49f8ab22ff088112f3c78b7db13d67fb9b53a7999ed3f6c56a7	1	1	t	t	\N	2023-07-31 09:57:57.384194	2023-07-31 14:05:46.35974
7	admin2	hienld@seacom.net.vn	\N	\N	pbkdf2:sha256:600000$WIrAUDiSBBZTDLJF$5df55d85d2d55c9566666ffd70bdfae38b14ee7ad9a8994a7c15c5249f2dfda9	1	1	f	t	\N	2023-08-01 03:04:52.035708	\N
1	admin	lamvt@osbholding.com		\N	pbkdf2:sha256:600000$V1CxCWKI19iVHEg6$b0350f7e5e69ed01433406c80d6ed31006ebb315bbfc015b41ba7e9990b44ead	3	1	t	t		2023-07-25 06:02:46.229586	2023-12-03 09:34:26.587905
12	ntphong	phongnt@seacom.net.vn	\N	\N	pbkdf2:sha256:600000$rpuduWNA4yEIJ3vP$6e19bc54821e85e3821ec0264a30cbe533d0819dee720f6fb1ba8014a4728888	1	1	t	t	\N	2023-11-30 02:09:51.19799	2023-12-16 13:17:45.615991
8	hienld	hienld@osbholding.com		\N	pbkdf2:sha256:600000$PQMqYe3ESrshzgsr$e5e88ce778785a7bf8474a3dc47f63cdda108d5174fc2fedfe5901802c4c4a80	1	1	t	t		2023-08-01 03:16:39.68152	2023-08-25 07:03:49.810451
\.


--
-- Name: OTT_Notifies_id_seq; Type: SEQUENCE SET; Schema: public; Owner: seacom
--

SELECT pg_catalog.setval('public."OTT_Notifies_id_seq"', 1, false);


--
-- Name: authEmpty_id_seq; Type: SEQUENCE SET; Schema: public; Owner: seacom
--

SELECT pg_catalog.setval('public."authEmpty_id_seq"', 1, false);


--
-- Name: comments_id_seq; Type: SEQUENCE SET; Schema: public; Owner: seacom
--

SELECT pg_catalog.setval('public.comments_id_seq', 1, false);


--
-- Name: departments_id_seq; Type: SEQUENCE SET; Schema: public; Owner: seacom
--

SELECT pg_catalog.setval('public.departments_id_seq', 2, true);


--
-- Name: emp_events_id_seq; Type: SEQUENCE SET; Schema: public; Owner: seacom
--

SELECT pg_catalog.setval('public.emp_events_id_seq', 1, false);


--
-- Name: emp_records_id_seq; Type: SEQUENCE SET; Schema: public; Owner: seacom
--

SELECT pg_catalog.setval('public.emp_records_id_seq', 1, false);


--
-- Name: emp_trains_id_seq; Type: SEQUENCE SET; Schema: public; Owner: seacom
--

SELECT pg_catalog.setval('public.emp_trains_id_seq', 1, false);


--
-- Name: emp_visitor_autos_id_seq; Type: SEQUENCE SET; Schema: public; Owner: seacom
--

SELECT pg_catalog.setval('public.emp_visitor_autos_id_seq', 1, false);


--
-- Name: emp_visitor_events_id_seq; Type: SEQUENCE SET; Schema: public; Owner: seacom
--

SELECT pg_catalog.setval('public.emp_visitor_events_id_seq', 1, false);


--
-- Name: emp_visitors_id_seq; Type: SEQUENCE SET; Schema: public; Owner: seacom
--

SELECT pg_catalog.setval('public.emp_visitors_id_seq', 1, false);


--
-- Name: messages_id_seq; Type: SEQUENCE SET; Schema: public; Owner: seacom
--

SELECT pg_catalog.setval('public.messages_id_seq', 1, true);


--
-- Name: notifications_id_seq; Type: SEQUENCE SET; Schema: public; Owner: seacom
--

SELECT pg_catalog.setval('public.notifications_id_seq', 28, true);


--
-- Name: parameters_id_seq; Type: SEQUENCE SET; Schema: public; Owner: seacom
--

SELECT pg_catalog.setval('public.parameters_id_seq', 11, true);


--
-- Name: posts_id_seq; Type: SEQUENCE SET; Schema: public; Owner: seacom
--

SELECT pg_catalog.setval('public.posts_id_seq', 1, false);


--
-- Name: roles_id_seq; Type: SEQUENCE SET; Schema: public; Owner: seacom
--

SELECT pg_catalog.setval('public.roles_id_seq', 3, true);


--
-- Name: users_id_seq; Type: SEQUENCE SET; Schema: public; Owner: seacom
--

SELECT pg_catalog.setval('public.users_id_seq', 13, true);


--
-- Name: OTT_Notifies OTT_Notifies_pkey; Type: CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public."OTT_Notifies"
    ADD CONSTRAINT "OTT_Notifies_pkey" PRIMARY KEY (id);


--
-- Name: alembic_version alembic_version_pkc; Type: CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.alembic_version
    ADD CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num);


--
-- Name: authEmpty authEmpty_pkey; Type: CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public."authEmpty"
    ADD CONSTRAINT "authEmpty_pkey" PRIMARY KEY (id);


--
-- Name: comments comments_pkey; Type: CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.comments
    ADD CONSTRAINT comments_pkey PRIMARY KEY (id);


--
-- Name: departments departments_pkey; Type: CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.departments
    ADD CONSTRAINT departments_pkey PRIMARY KEY (id);


--
-- Name: emp_events emp_events_pkey; Type: CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.emp_events
    ADD CONSTRAINT emp_events_pkey PRIMARY KEY (id);


--
-- Name: emp_records emp_records_pkey; Type: CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.emp_records
    ADD CONSTRAINT emp_records_pkey PRIMARY KEY (id);


--
-- Name: emp_trains emp_trains_pkey; Type: CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.emp_trains
    ADD CONSTRAINT emp_trains_pkey PRIMARY KEY (id);


--
-- Name: emp_visitor_autos emp_visitor_autos_pkey; Type: CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.emp_visitor_autos
    ADD CONSTRAINT emp_visitor_autos_pkey PRIMARY KEY (id);


--
-- Name: emp_visitor_events emp_visitor_events_pkey; Type: CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.emp_visitor_events
    ADD CONSTRAINT emp_visitor_events_pkey PRIMARY KEY (id);


--
-- Name: emp_visitors emp_visitors_pkey; Type: CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.emp_visitors
    ADD CONSTRAINT emp_visitors_pkey PRIMARY KEY (id);


--
-- Name: messages messages_pkey; Type: CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.messages
    ADD CONSTRAINT messages_pkey PRIMARY KEY (id);


--
-- Name: notifications notifications_pkey; Type: CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.notifications
    ADD CONSTRAINT notifications_pkey PRIMARY KEY (id);


--
-- Name: parameters parameters_pkey; Type: CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.parameters
    ADD CONSTRAINT parameters_pkey PRIMARY KEY (id);


--
-- Name: posts posts_pkey; Type: CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.posts
    ADD CONSTRAINT posts_pkey PRIMARY KEY (id);


--
-- Name: roles roles_name_key; Type: CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.roles
    ADD CONSTRAINT roles_name_key UNIQUE (name);


--
-- Name: roles roles_pkey; Type: CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.roles
    ADD CONSTRAINT roles_pkey PRIMARY KEY (id);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: ix_OTT_Notifies_sent; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX "ix_OTT_Notifies_sent" ON public."OTT_Notifies" USING btree (sent);


--
-- Name: ix_OTT_Notifies_timestamp; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX "ix_OTT_Notifies_timestamp" ON public."OTT_Notifies" USING btree ("timestamp");


--
-- Name: ix_authEmpty_id; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX "ix_authEmpty_id" ON public."authEmpty" USING btree (id);


--
-- Name: ix_comments_timestamp; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_comments_timestamp ON public.comments USING btree ("timestamp");


--
-- Name: ix_departments_name; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_departments_name ON public.departments USING btree (name);


--
-- Name: ix_emp_events_emp_id; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_emp_events_emp_id ON public.emp_events USING btree (emp_id);


--
-- Name: ix_emp_records_emp_id; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_emp_records_emp_id ON public.emp_records USING btree (emp_id);


--
-- Name: ix_emp_records_emp_id_index; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_emp_records_emp_id_index ON public.emp_records USING btree (emp_id_index);


--
-- Name: ix_emp_records_latest_event_time; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_emp_records_latest_event_time ON public.emp_records USING btree (latest_event_time);


--
-- Name: ix_emp_trains_in_progress; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_emp_trains_in_progress ON public.emp_trains USING btree (in_progress);


--
-- Name: ix_emp_trains_name; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_emp_trains_name ON public.emp_trains USING btree (name);


--
-- Name: ix_emp_trains_trained; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_emp_trains_trained ON public.emp_trains USING btree (trained);


--
-- Name: ix_emp_visitor_autos_emp_visitor_id; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_emp_visitor_autos_emp_visitor_id ON public.emp_visitor_autos USING btree (emp_visitor_id);


--
-- Name: ix_emp_visitor_events_emp_visitor_id; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_emp_visitor_events_emp_visitor_id ON public.emp_visitor_events USING btree (emp_visitor_id);


--
-- Name: ix_emp_visitor_events_end_time; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_emp_visitor_events_end_time ON public.emp_visitor_events USING btree (end_time);


--
-- Name: ix_emp_visitor_events_start_time; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_emp_visitor_events_start_time ON public.emp_visitor_events USING btree (start_time);


--
-- Name: ix_emp_visitor_events_timestamp; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_emp_visitor_events_timestamp ON public.emp_visitor_events USING btree ("timestamp");


--
-- Name: ix_emp_visitor_events_user_id; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_emp_visitor_events_user_id ON public.emp_visitor_events USING btree (user_id);


--
-- Name: ix_emp_visitors_company; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_emp_visitors_company ON public.emp_visitors USING btree (company);


--
-- Name: ix_emp_visitors_name; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_emp_visitors_name ON public.emp_visitors USING btree (name);


--
-- Name: ix_emp_visitors_vip; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_emp_visitors_vip ON public.emp_visitors USING btree (vip);


--
-- Name: ix_messages_timestamp; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_messages_timestamp ON public.messages USING btree ("timestamp");


--
-- Name: ix_notifications_name; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_notifications_name ON public.notifications USING btree (name);


--
-- Name: ix_notifications_timestamp; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_notifications_timestamp ON public.notifications USING btree ("timestamp");


--
-- Name: ix_parameters_name; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_parameters_name ON public.parameters USING btree (name);


--
-- Name: ix_posts_timestamp; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_posts_timestamp ON public.posts USING btree ("timestamp");


--
-- Name: ix_roles_default; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_roles_default ON public.roles USING btree ("default");


--
-- Name: ix_users_email; Type: INDEX; Schema: public; Owner: seacom
--

CREATE UNIQUE INDEX ix_users_email ON public.users USING btree (email);


--
-- Name: ix_users_emp_code; Type: INDEX; Schema: public; Owner: seacom
--

CREATE UNIQUE INDEX ix_users_emp_code ON public.users USING btree (emp_code);


--
-- Name: ix_users_id; Type: INDEX; Schema: public; Owner: seacom
--

CREATE INDEX ix_users_id ON public.users USING btree (id);


--
-- Name: ix_users_username; Type: INDEX; Schema: public; Owner: seacom
--

CREATE UNIQUE INDEX ix_users_username ON public.users USING btree (username);


--
-- Name: OTT_Notifies OTT_Notifies_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public."OTT_Notifies"
    ADD CONSTRAINT "OTT_Notifies_user_id_fkey" FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- Name: comments comments_author_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.comments
    ADD CONSTRAINT comments_author_id_fkey FOREIGN KEY (author_id) REFERENCES public.users(id);


--
-- Name: comments comments_post_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.comments
    ADD CONSTRAINT comments_post_id_fkey FOREIGN KEY (post_id) REFERENCES public.posts(id);


--
-- Name: emp_events emp_events_emp_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.emp_events
    ADD CONSTRAINT emp_events_emp_id_fkey FOREIGN KEY (emp_id) REFERENCES public.users(id);


--
-- Name: emp_records emp_records_emp_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.emp_records
    ADD CONSTRAINT emp_records_emp_id_fkey FOREIGN KEY (emp_id) REFERENCES public.users(id);


--
-- Name: emp_visitor_autos emp_visitor_autos_emp_visitor_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.emp_visitor_autos
    ADD CONSTRAINT emp_visitor_autos_emp_visitor_id_fkey FOREIGN KEY (emp_visitor_id) REFERENCES public.emp_visitors(id);


--
-- Name: emp_visitor_events emp_visitor_events_emp_visitor_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.emp_visitor_events
    ADD CONSTRAINT emp_visitor_events_emp_visitor_id_fkey FOREIGN KEY (emp_visitor_id) REFERENCES public.emp_visitors(id);


--
-- Name: emp_visitor_events emp_visitor_events_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.emp_visitor_events
    ADD CONSTRAINT emp_visitor_events_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- Name: messages messages_recipient_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.messages
    ADD CONSTRAINT messages_recipient_id_fkey FOREIGN KEY (recipient_id) REFERENCES public.users(id);


--
-- Name: messages messages_sender_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.messages
    ADD CONSTRAINT messages_sender_id_fkey FOREIGN KEY (sender_id) REFERENCES public.users(id);


--
-- Name: notifications notifications_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.notifications
    ADD CONSTRAINT notifications_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- Name: posts posts_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.posts
    ADD CONSTRAINT posts_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- Name: users users_department_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_department_id_fkey FOREIGN KEY (department_id) REFERENCES public.departments(id);


--
-- Name: users users_role_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: seacom
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_role_id_fkey FOREIGN KEY (role_id) REFERENCES public.roles(id);


--
-- PostgreSQL database dump complete
--

