export default {
  async fetch(request: Request): Promise<Response> {
    const url = new URL(request.url);
    console.log("incoming request headers", Object.fromEntries(request.headers));
    if (url.pathname === "/healthz") {
      console.log("healthz ok 200");
      return new Response("ok", { status: 200 });
    }
    return new Response("hello", { status: 200 });
  },
};
