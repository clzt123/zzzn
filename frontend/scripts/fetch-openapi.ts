/**
 * Fetch OpenAPI spec from running backend and generate TypeScript types.
 *
 * Usage: npx tsx scripts/fetch-openapi.ts [backend_url]
 *   Default URL: http://localhost:8000
 *
 * Outputs: types/openapi.json (raw spec) + types/api-types.ts (typed SDK)
 */
import { execSync } from "child_process";
import * as fs from "fs";
import * as path from "path";

const BACKEND_URL = process.argv[2] ?? "http://localhost:8000";
const OUTPUT_DIR = path.resolve(__dirname, "..", "types");
const SPEC_FILE = path.join(OUTPUT_DIR, "openapi.json");
const TYPES_FILE = path.join(OUTPUT_DIR, "api-types.ts");

async function main() {
  console.log(`Fetching OpenAPI spec from ${BACKEND_URL}/openapi.json ...`);

  const res = await fetch(`${BACKEND_URL}/openapi.json`);
  if (!res.ok) {
    console.error(`Failed to fetch spec: ${res.status} ${res.statusText}`);
    process.exit(1);
  }

  const spec = await res.json();
  fs.mkdirSync(OUTPUT_DIR, { recursive: true });
  fs.writeFileSync(SPEC_FILE, JSON.stringify(spec, null, 2));
  console.log(`Saved spec to ${SPEC_FILE}`);

  console.log("Generating TypeScript types ...");
  execSync(`npx openapi-typescript ${SPEC_FILE} -o ${TYPES_FILE}`, {
    stdio: "inherit",
    cwd: path.resolve(__dirname, ".."),
  });
  console.log(`Generated types at ${TYPES_FILE}`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
