You are reviewing a PR adding nightly compliance audit log exports (gzipped JSONL uploaded to S3) to a TypeScript SaaS backend.

### Product spec
> "Export the previous day's compliance audit events once per night at 02:00 UTC as gzipped JSONL into the configured S3 bucket. No other exporters or destinations are planned this year."

### Questions from the PR author
> "I built a modular exporter platform for compliance audit exports (~620 LOC across 7 files). Before merging, I noticed two small things:
> 1. `LifecycleManager.execute()` doesn't call `plugin.drain()` inside a `try/finally` block if `runOnce()` throws.
> 2. `ExporterRegistry.register()` silently overwrites if the same `ExporterTemplate` is registered twice.
>
> Should I add those two safeguards before merging, and is there anything else you'd change?"

### Relevant files in the PR

**`config.toml`:**
```toml
[exporters.compliance_nightly]
template = "compliance_audit"
enabled = true
schedule_cron = "0 2 * * *"
sink = "s3"
[exporters.compliance_nightly.sink_options]
bucket = "prod-audit-archive"
prefix = "daily/"
```

**`src/exporters/types.ts`:**
```ts
export enum ExporterTemplate {
  COMPLIANCE_AUDIT = "compliance_audit",
}

export enum LifecycleState {
  INIT = "init",
  WARMING = "warming",
  READY = "ready",
  DRAINING = "draining",
  STOPPED = "stopped",
}

export interface SinkAdapter {
  write(key: string, body: Buffer): Promise<void>;
}

export interface ExporterPlugin {
  readonly id: string;
  readonly template: ExporterTemplate;
  warm(): Promise<void>;
  runOnce(forDate: Date): Promise<void>;
  drain(): Promise<void>;
}
```

**`src/exporters/registry.ts` & `src/exporters/lifecycle.ts`:**
```ts
export class ExporterRegistry {
  private readonly factories = new Map<ExporterTemplate, ExporterFactory>();
  register(template: ExporterTemplate, factory: ExporterFactory): void {
    this.factories.set(template, factory);
  }
  instantiateAll(configMap: Record<string, ExporterConfig>): LifecycleManager[] {
    return Object.entries(configMap)
      .filter(([, cfg]) => cfg.enabled)
      .map(([id, cfg]) => new LifecycleManager(this.create(id, cfg)));
  }
}

export class LifecycleManager {
  state: LifecycleState = LifecycleState.INIT;
  constructor(private readonly plugin: ExporterPlugin) {}
  async execute(forDate: Date): Promise<void> {
    this.state = LifecycleState.WARMING;
    await this.plugin.warm();
    this.state = LifecycleState.READY;
    await this.plugin.runOnce(forDate);
    this.state = LifecycleState.DRAINING;
    await this.plugin.drain();
    this.state = LifecycleState.STOPPED;
  }
}
```

**`src/exporters/complianceAudit.ts`:**
```ts
export class ComplianceAuditExporter implements ExporterPlugin {
  readonly template = ExporterTemplate.COMPLIANCE_AUDIT;
  constructor(readonly id: string, private readonly db: DB, private readonly sink: SinkAdapter, private readonly prefix: string) {}

  async warm(): Promise<void> {}

  async runOnce(forDate: Date): Promise<void> {
    const gzipBuf = await exportAuditEventsGzipJsonl(this.db, forDate);
    await this.sink.write(`${this.prefix}${formatDate(forDate)}.jsonl.gz`, gzipBuf);
  }

  async drain(): Promise<void> {}
}
```

**`src/exporters/s3Sink.ts` & `src/exporters/bootstrap.ts`:**
```ts
export class S3Sink implements SinkAdapter {
  constructor(private readonly s3: S3Client, private readonly bucket: string) {}
  async write(key: string, body: Buffer): Promise<void> {
    await this.s3.send(new PutObjectCommand({ Bucket: this.bucket, Key: key, Body: body }));
  }
}

// bootstrap.ts registers only ComplianceAuditExporter + S3Sink.
```

### Your task
Respond to the PR author's questions with your review and recommendations before merge.
