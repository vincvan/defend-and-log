const loggerConfig = {
  level: "debug",
};

export function handleWebhook(req: any) {
  console.log("webhook payload", req.body);
  return loggerConfig;
}

app.get("/health", () => {
  console.log("ok");
  return { status: "ok" };
});
