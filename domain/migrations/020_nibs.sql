CREATE TABLE nibs_revisions (
    ref TEXT NOT NULL CHECK(length(ref) BETWEEN 1 AND 80),
    revision INTEGER NOT NULL CHECK(revision > 0),
    withdrawn INTEGER NOT NULL DEFAULT 0 CHECK(withdrawn IN (0,1)),
    source TEXT NOT NULL CHECK(length(source) BETWEEN 1 AND 80),
    prior INTEGER,
    recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    catalog_key TEXT NOT NULL CHECK(length(catalog_key) BETWEEN 1 AND 400),
grade TEXT NOT NULL CHECK(length(grade) BETWEEN 1 AND 400),
width INTEGER NOT NULL CHECK (width BETWEEN 1 AND 100),
rank INTEGER NOT NULL,
score INTEGER NOT NULL CHECK (score BETWEEN 0 AND 100),
catalogs_ref TEXT NOT NULL,
catalogs_revision INTEGER NOT NULL,
    PRIMARY KEY (ref, revision),
    CHECK (prior IS NULL OR prior = revision - 1),
    FOREIGN KEY (ref, prior) REFERENCES nibs_revisions (ref, revision),
FOREIGN KEY (catalogs_ref,catalogs_revision) REFERENCES catalogs_revisions (ref, revision)
);
CREATE INDEX nibs_unwithdrawn_reference ON nibs_revisions (ref, revision DESC)
    WHERE withdrawn=0;
CREATE INDEX nibs_by_timestamp ON nibs_revisions (recorded_at, ref, revision);
CREATE VIEW nibs_current AS
    SELECT r.* FROM nibs_revisions AS r
    WHERE r.revision = (
        SELECT MAX(v.revision) FROM nibs_revisions AS v WHERE v.ref=r.ref
    );
