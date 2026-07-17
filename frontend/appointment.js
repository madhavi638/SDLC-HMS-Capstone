function byId(id) {
  return document.getElementById(id);
}

function value(id) {
  return byId(id).value.trim();
}

function createPayload() {
  return {
    patient_id: value("patient_id"),
    doctor_id: value("doctor_id"),
    room_id: value("room_id") || null,
    appointment_type: value("appointment_type") || "IN_PERSON",
    starts_at: value("starts_at"),
    ends_at: value("ends_at"),
    reason: value("reason") || null
  };
}

function reschedulePayload() {
  return {
    new_starts_at: value("starts_at"),
    new_ends_at: value("ends_at"),
    new_room_id: value("room_id") || null
  };
}

function cancelPayload() {
  return {
    cancellation_reason: value("reason") || "Requested by patient"
  };
}

function listQuery() {
  return {
    view_mode: "calendar",
    doctor_id: value("doctor_id") || null,
    patient_id: value("patient_id") || null,
    room_id: value("room_id") || null,
    status: null,
    start_date: value("starts_at").slice(0, 10),
    end_date: value("ends_at").slice(0, 10)
  };
}

function show(payload) {
  byId("output").textContent = JSON.stringify(payload, null, 2);
}

byId("buildCreate").addEventListener("click", function () {
  show(createPayload());
});

byId("buildReschedule").addEventListener("click", function () {
  show(reschedulePayload());
});

byId("buildCancel").addEventListener("click", function () {
  show(cancelPayload());
});

byId("buildList").addEventListener("click", function () {
  show(listQuery());
});
