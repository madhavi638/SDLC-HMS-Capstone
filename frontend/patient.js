function byId(id) {
  return document.getElementById(id);
}

function buildPayload() {
  return {
    first_name: byId("first_name").value.trim(),
    last_name: byId("last_name").value.trim(),
    date_of_birth: byId("dob").value.trim(),
    email: byId("email").value.trim()
  };
}

byId("submitBtn").addEventListener("click", function () {
  var payload = buildPayload();
  byId("output").textContent = JSON.stringify(payload, null, 2);
});
