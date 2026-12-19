const fs = require("node:fs");
fs.copyFileSync("index.html", "dist/index.html");
fs.writeFileSync(
  "dist/NOTICE.txt",
  ["react", "react-dom", "scheduler", "lucide-react"]
    .map(
      (name) =>
        name +
        "\n" +
        fs.readFileSync("node_modules/" + name + "/LICENSE", "utf8"),
    )
    .join("\n\n"),
);
