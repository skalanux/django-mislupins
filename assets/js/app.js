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

Alpine.start();
