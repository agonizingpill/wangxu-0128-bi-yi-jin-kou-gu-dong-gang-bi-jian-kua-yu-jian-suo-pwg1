CREATE TABLE appraisals_revisions (
    ref TEXT NOT NULL CHECK(length(ref) BETWEEN 1 AND 80),
    revision INTEGER NOT NULL CHECK(revision > 0),
    withdrawn INTEGER NOT NULL DEFAULT 0 CHECK(withdrawn IN (0,1)),
    source TEXT NOT NULL CHECK(length(source) BETWEEN 1 AND 80),
    prior INTEGER,
    recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    query_key TEXT NOT NULL CHECK(length(query_key) BETWEEN 1 AND 400),
evidence TEXT NOT NULL CHECK(length(evidence) BETWEEN 1 AND 400),
confidence INTEGER NOT NULL CHECK (confidence BETWEEN 0 AND 100),
rank INTEGER NOT NULL,
score INTEGER NOT NULL CHECK (score BETWEEN 0 AND 100),
queries_ref TEXT NOT NULL,
queries_revision INTEGER NOT NULL,
    PRIMARY KEY (ref, revision),
    CHECK (prior IS NULL OR prior = revision - 1),
    FOREIGN KEY (ref, prior) REFERENCES appraisals_revisions (ref, revision),
FOREIGN KEY (queries_ref,queries_revision) REFERENCES queries_revisions (ref, revision)
);
CREATE INDEX appraisals_unwithdrawn_reference ON appraisals_revisions (ref, revision DESC)
    WHERE withdrawn=0;
CREATE INDEX appraisals_by_timestamp ON appraisals_revisions (recorded_at, ref, revision);
CREATE VIEW appraisals_current AS
    SELECT r.* FROM appraisals_revisions AS r
    WHERE r.revision = (
        SELECT MAX(v.revision) FROM appraisals_revisions AS v WHERE v.ref=r.ref
    );
