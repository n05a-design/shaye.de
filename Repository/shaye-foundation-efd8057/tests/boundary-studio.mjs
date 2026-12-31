import assert from "node:assert/strict";
import { gate } from "../studio/boundary.mjs";
const { handle, token } = gate(4336);
const headers = {
  host: "127.0.0.1:4336",
  origin: "http://127.0.0.1:4336",
  "content-type": "application/json",
  "x-studio": token,
};
const post = (h, url = "/save") =>
  handle({
    method: "POST",
    url,
    headers: { ...headers, ...h },
    async *[Symbol.asyncIterator]() {
      yield Buffer.from("{}");
    },
  });
assert.deepEqual(await post({}), {});
for (const h of [
  { origin: "null" },
  { host: "localhost" },
  { origin: "" },
  { "x-studio": "" },
  { "sec-fetch-site": "cross-site" },
])
  await assert.rejects(post(h), { status: 403 });
for (const path of ["/../x", "/%2e%2e", "/save?file=x"])
  await assert.rejects(post({}, path), { status: 400 });
console.log("PASS Host, Origin, CSRF, Fetch Metadata, traversal");
