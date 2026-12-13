CREATE TABLE calendar(day text PRIMARY KEY);
CREATE TABLE raw_events(source_id integer NOT NULL, ticket integer NOT NULL,
 team text NOT NULL, event_time text NOT NULL, kind text NOT NULL);
