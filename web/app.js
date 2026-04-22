const form = document.querySelector("#order-form");
const orderTypeField = document.querySelector("#order-type");
const priceField = document.querySelector("#price-field");
const submitButton = document.querySelector("#submit-button");
const requestOutput = document.querySelector("#request-output");
const responseOutput = document.querySelector("#response-output");
const statusBanner = document.querySelector("#status-banner");

function setBanner(kind, text) {
  statusBanner.className = `status-banner ${kind}`;
  statusBanner.textContent = text;
}

function syncPriceVisibility() {
  const showPrice = orderTypeField.value === "LIMIT";
  priceField.classList.toggle("hidden", !showPrice);
  const input = priceField.querySelector("input");
  input.required = showPrice;
  if (!showPrice) {
    input.value = "";
  }
}

function prettyPrint(value) {
  return JSON.stringify(value, null, 2);
}

orderTypeField.addEventListener("change", syncPriceVisibility);
syncPriceVisibility();

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  submitButton.disabled = true;
  setBanner("neutral", "Submitting order to the Python backend...");

  const formData = new FormData(form);
  const payload = Object.fromEntries(formData.entries());

  if (!payload.price) {
    delete payload.price;
  }

  requestOutput.textContent = prettyPrint(payload);
  responseOutput.textContent = "Waiting for response...";

  try {
    const response = await fetch("/api/orders", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Unknown error.");
    }

    setBanner("success", data.message);
    requestOutput.textContent = prettyPrint(data.request);
    responseOutput.textContent = prettyPrint(data.response);
  } catch (error) {
    setBanner("error", error.message);
    responseOutput.textContent = prettyPrint({ error: error.message });
  } finally {
    submitButton.disabled = false;
  }
});
