CREATE TABLE catalogs_revisions (
    ref TEXT NOT NULL CHECK(length(ref) BETWEEN 1 AND 80),
    revision INTEGER NOT NULL CHECK(revision > 0),
    withdrawn INTEGER NOT NULL DEFAULT 0 CHECK(withdrawn IN (0,1)),
    source TEXT NOT NULL CHECK(length(source) BETWEEN 1 AND 80),
    prior INTEGER,
    recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    maker TEXT NOT NULL CHECK(length(maker) BETWEEN 1 AND 400),
model TEXT NOT NULL CHECK(length(model) BETWEEN 1 AND 400),
decade INTEGER NOT NULL CHECK (decade BETWEEN 1800 AND 2100),
rank INTEGER NOT NULL,
score INTEGER NOT NULL CHECK (score BETWEEN 0 AND 100),
    PRIMARY KEY (ref, revision),
    CHECK (prior IS NULL OR prior = revision - 1),
    FOREIGN KEY (ref, prior) REFERENCES catalogs_revisions (ref, revision)
);
CREATE INDEX catalogs_unwithdrawn_reference ON catalogs_revisions (ref, revision DESC)
    WHERE withdrawn=0;
CREATE INDEX catalogs_by_timestamp ON catalogs_revisions (recorded_at, ref, revision);
CREATE VIEW catalogs_current AS
    SELECT r.* FROM catalogs_revisions AS r
    WHERE r.revision = (
        SELECT MAX(v.revision) FROM catalogs_revisions AS v WHERE v.ref=r.ref
    );
