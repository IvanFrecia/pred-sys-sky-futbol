# Pred_sys_sKy — optional container image (Next.js standalone + baked reports data)
# Local-first project; cloud packaging is experimental / untested in this release.

FROM node:20-bookworm-slim AS deps
WORKDIR /app/web
COPY web/package.json web/package-lock.json ./
RUN npm ci

FROM node:20-bookworm-slim AS builder
WORKDIR /app
COPY --from=deps /app/web/node_modules ./web/node_modules
COPY web ./web
# Bake analytics artifacts for hosted read path
COPY reports ./data/reports
COPY snapshots ./data/snapshots
COPY logs ./data/logs
COPY CORE_IDEA.md ./data/CORE_IDEA.md
COPY PLAN_FULL_DATA_REPORT.md ./data/PLAN_FULL_DATA_REPORT.md
COPY docs ./data/docs
# Ensure PDF exports exist for download in hosted image
RUN test -f ./data/reports/FULL_DATA_REPORT_latest.pdf || \
    (echo "WARN: no FULL_DATA_REPORT_latest.pdf — generate locally with: python -m src.cli pdf" && true)
ENV PRED_SKY_ROOT=/app/data
ENV NEXT_TELEMETRY_DISABLED=1
WORKDIR /app/web
RUN npm run build

FROM node:20-bookworm-slim AS runner
WORKDIR /app
ENV NODE_ENV=production
ENV NEXT_TELEMETRY_DISABLED=1
ENV PORT=8080
ENV HOSTNAME=0.0.0.0
ENV PRED_SKY_ROOT=/app/data
ENV PRED_SKY_REQUIRE_AUTH=1

RUN addgroup --system --gid 1001 nodejs && adduser --system --uid 1001 nextjs

COPY --from=builder /app/data ./data
COPY --from=builder /app/web/public ./web/public
COPY --from=builder --chown=nextjs:nodejs /app/web/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/web/.next/static ./web/.next/static

USER nextjs
EXPOSE 8080
# standalone server is at server.js under web/ when app lives in web/
CMD ["node", "web/server.js"]
