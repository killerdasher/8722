# Architecture decision 001 · Offline first

```mermaid
flowchart LR
    CLI[CLI] --> Policy[Path admission and resource limits]
    Policy --> Review[Repository and manifest checks]
    Policy --> Import[Document and SARIF ingestion]
    Review --> Store[Versioned case records]
    Import --> Store
    CLI --> Fetch[Publisher operation or cached replay]
    Fetch --> Store
    Store --> Reports[Reports and comparison]
    Store --> Verify[Source fingerprint verification]
    Store --> Counts[Severity counts]
    Counts --> Model[Optional model summary]
```

The content digest identifies the saved bytes. Trust in the publisher and the accuracy of an interpretation require separate evidence. The verify command reads a supplied local file through the same admission policy used by ingestion.
A single foreground Python process admits a named directory or document. Inspection uses bounded reads and treats content as data. Core records use versioned JSON, addressed by SHA-256. An identical observation can be replayed without a database migration. New schema versions require an explicit reader. Reports render stored evidence without executing markup.

The trust boundary includes the local OS, a private case store and a stationary source snapshot. Concurrent hostile filesystem mutation is outside this prototype's guarantee. Use a read-only snapshot for shared source trees. Source paths can themselves identify projects. Review exports before sharing.

SQLite stores disposable file-review checkpoints and source-cache indexes. Completed case records are immutable content-addressed JSON. A rerun validates the current bytes before cache reuse. Local case directories and writable cache databases are trusted storage. Stop active commands before backing up or restoring the complete case directory.

The source adapter constructs a fixed HTTPS operation for each accepted key. Only the fetch command with explicit online selection uses it. Provider summaries receive a histogram of four known severity labels. Counts and optional suggestions remain separate from evidence. The CLI, provider connection and review process exit together.
