import htmx from "htmx.org";
import Alpine from "alpinejs";

window.htmx = htmx;
window.Alpine = Alpine;

document.addEventListener("htmx:responseError", (event) => {
  if (event.detail.xhr.status === 401) {
    return;
  }
  console.error("HTMX response error", event.detail);
});

document.body.addEventListener("htmx:afterSwap", (event) => {
  if (
    event.detail.target.id === "collection-detail" &&
    window.matchMedia("(max-width: 1023px)").matches
  ) {
    event.detail.target.scrollIntoView({ behavior: "smooth", block: "start" });
  }
});

Alpine.start();
