import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const config = JSON.parse(fs.readFileSync(path.join(__dirname, "config.json"), "utf8"));
const dataDir = path.join(__dirname, "data");
const outPath = path.join(dataDir, "github.json");

const token = process.env.GITHUB_TOKEN;
if (!token) {
  console.log("[fetch] No GITHUB_TOKEN set — skipping API fetch (render.mjs will use sample data).");
  process.exit(0);
}

const query = `
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 8, orderBy: { field: SIZE, direction: DESC }) {
          edges {
            size
            node { name color }
          }
        }
      }
    }
    pullRequests { totalCount }
    issues { totalCount }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
            contributionLevel
          }
        }
      }
    }
  }
}
`;

const res = await fetch("https://api.github.com/graphql", {
  method: "POST",
  headers: {
    Authorization: `Bearer ${token}`,
    "Content-Type": "application/json",
    "User-Agent": `${config.username}-profile-cards`,
  },
  body: JSON.stringify({ query, variables: { login: config.username } }),
});

if (!res.ok) {
  throw new Error(`GitHub GraphQL failed: ${res.status} ${await res.text()}`);
}

const json = await res.json();
if (json.errors?.length) {
  throw new Error(`GitHub GraphQL errors: ${JSON.stringify(json.errors)}`);
}

const user = json.data?.user;
if (!user) {
  throw new Error(`User "${config.username}" not found.`);
}

const stars = user.repositories.nodes.reduce((sum, r) => sum + (r.stargazerCount || 0), 0);
const langTotals = new Map();
for (const repo of user.repositories.nodes) {
  for (const edge of repo.languages?.edges || []) {
    const name = edge.node.name;
    langTotals.set(name, (langTotals.get(name) || 0) + edge.size);
  }
}

const totalBytes = [...langTotals.values()].reduce((a, b) => a + b, 0) || 1;
const languages = [...langTotals.entries()]
  .sort((a, b) => b[1] - a[1])
  .slice(0, 6)
  .map(([name, size]) => ({ name, percent: Math.round((size / totalBytes) * 100) }));

const days = user.contributionsCollection.contributionCalendar.weeks.flatMap((w) => w.contributionDays);
const payload = {
  sample: false,
  fetchedAt: new Date().toISOString(),
  username: config.username,
  followers: user.followers.totalCount,
  stats: {
    commits:
      user.contributionsCollection.totalCommitContributions +
      user.contributionsCollection.restrictedContributionsCount,
    prs: user.pullRequests.totalCount,
    issues: user.issues.totalCount,
    stars,
    repos: user.repositories.totalCount,
  },
  languages,
  calendar: {
    total: user.contributionsCollection.contributionCalendar.totalContributions,
    days,
  },
};

fs.mkdirSync(dataDir, { recursive: true });
fs.writeFileSync(outPath, JSON.stringify(payload, null, 2));
console.log(`[fetch] Wrote real GitHub data for ${config.username} -> ${outPath}`);
