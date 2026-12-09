CREATE TABLE queries_revisions (
    ref TEXT NOT NULL CHECK(length(ref) BETWEEN 1 AND 80),
    revision INTEGER NOT NULL CHECK(revision > 0),
    withdrawn INTEGER NOT NULL DEFAULT 0 CHECK(withdrawn IN (0,1)),
    source TEXT NOT NULL CHECK(length(source) BETWEEN 1 AND 80),
    prior INTEGER,
    recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    translation_key TEXT NOT NULL CHECK(length(translation_key) BETWEEN 1 AND 400),
buyer TEXT NOT NULL CHECK(length(buyer) BETWEEN 1 AND 400),
year INTEGER NOT NULL CHECK (year BETWEEN 1800 AND 2100),
rank INTEGER NOT NULL,
score INTEGER NOT NULL CHECK (score BETWEEN 0 AND 100),
translations_ref TEXT NOT NULL,
translations_revision INTEGER NOT NULL,
    PRIMARY KEY (ref, revision),
    CHECK (prior IS NULL OR prior = revision - 1),
    FOREIGN KEY (ref, prior) REFERENCES queries_revisions (ref, revision),
FOREIGN KEY (translations_ref,translations_revision) REFERENCES translations_revisions (ref, revision)
);
CREATE INDEX queries_unwithdrawn_reference ON queries_revisions (ref, revision DESC)
    WHERE withdrawn=0;
CREATE INDEX queries_by_timestamp ON queries_revisions (recorded_at, ref, revision);
CREATE VIEW queries_current AS
    SELECT r.* FROM queries_revisions AS r
    WHERE r.revision = (
        SELECT MAX(v.revision) FROM queries_revisions AS v WHERE v.ref=r.ref
    );
