# Architecture decision 001 · Offline first
A single foreground Python process admits a named directory or document. Inspection uses bounded reads and treats content as data. Core records use versioned JSON, addressed by SHA-256. An identical observation can be replayed without a database migration. New schema versions require an explicit reader. Reports render stored evidence without executing markup.

The trust boundary includes the local OS, a private case store and a stationary source snapshot. Concurrent hostile filesystem mutation is outside this prototype's guarantee. Use a read-only snapshot for shared source trees. Source paths can themselves identify projects. Review exports before sharing.

SQLite stores disposable file-review checkpoints and source-cache indexes. Completed case records are immutable content-addressed JSON. A rerun validates the current bytes before cache reuse. Local case directories and writable cache databases are trusted storage. Stop active commands before backing up or restoring the complete case directory.

The source adapter constructs a fixed HTTPS operation for each accepted key. Only the fetch command with explicit online selection uses it. Provider summaries receive a histogram of four known severity labels. Counts and optional suggestions remain separate from evidence. The CLI, provider connection and review process exit together.
