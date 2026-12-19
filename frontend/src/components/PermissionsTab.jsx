import { useEffect, useState } from "react";
import { Timer } from "lucide-react";
import api from "../api/client";

export default function PermissionsTab({ flash }) {
  const [requests, setRequests] = useState([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);

  const [form, setForm] = useState({
    permission_type: "late_arrival",
    request_date: new Date().toISOString().slice(0, 10),
    start_time: "09:30",
    end_time: "10:30",
    reason: "",
  });

  const loadPermissions = async () => {
    try {
      const res = await api.get("/permissions/me");
      setRequests(res.data);
    } catch {
      flash("Could not load permission requests.", true);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadPermissions();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (form.end_time && form.end_time <= form.start_time) {
      flash("End time must be after start time.", true);
      return;
    }

    setSubmitting(true);
    try {
      await api.post("/permissions/apply", {
        permission_type: form.permission_type,
        request_date: form.request_date,
        start_time: form.start_time,
        end_time: form.end_time || null,
        reason: form.reason.trim(),
      });
      setForm((prev) => ({ ...prev, reason: "" }));
      flash("Permission request submitted!");
      loadPermissions();
    } catch (err) {
      flash(err.response?.data?.detail || "Failed to submit request.", true);
    } finally {
      setSubmitting(false);
    }
  };

  const formatType = (type) =>
    (type || "").replaceAll("_", " ").replace(/\b\w/g, (c) => c.toUpperCase());

  return (
    <div className="grid md:grid-cols-2 gap-6">
      {/* Apply Permission Form */}
      <form
        onSubmit={handleSubmit}
        className="bg-white border border-slate-200 rounded-xl p-5 space-y-4"
      >
        <h2 className="text-sm font-semibold text-slate-900 flex items-center gap-2">
          <Timer className="w-4 h-4 text-slate-600" />
          Apply for Permission
        </h2>

        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="block text-xs text-slate-600 mb-1">Type</label>
            <select
              value={form.permission_type}
              onChange={(e) =>
                setForm({ ...form, permission_type: e.target.value })
              }
              className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
            >
              <option value="late_arrival">Late Arrival</option>
              <option value="early_departure">Early Departure</option>
              <option value="short_absence">Short Absence</option>
            </select>
          </div>

          <div>
            <label className="block text-xs text-slate-600 mb-1">Date</label>
            <input
              type="date"
              required
              value={form.request_date}
              onChange={(e) =>
                setForm({ ...form, request_date: e.target.value })
              }
              className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
            />
          </div>
        </div>

        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="block text-xs text-slate-600 mb-1">
              Start Time
            </label>
            <input
              type="time"
              required
              value={form.start_time}
              onChange={(e) => setForm({ ...form, start_time: e.target.value })}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
            />
          </div>

          <div>
            <label className="block text-xs text-slate-600 mb-1">
              End Time (optional)
            </label>
            <input
              type="time"
              value={form.end_time}
              onChange={(e) => setForm({ ...form, end_time: e.target.value })}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
            />
          </div>
        </div>

        <div>
          <label className="block text-xs text-slate-600 mb-1">Reason</label>
          <textarea
            required
            rows={2}
            value={form.reason}
            onChange={(e) => setForm({ ...form, reason: e.target.value })}
            placeholder="Traffic delay, doctor appointment, etc."
            className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
          />
        </div>

        <button
          type="submit"
          disabled={submitting}
          className="w-full py-2 bg-slate-900 text-white rounded-lg text-sm font-medium hover:bg-slate-800 disabled:opacity-50 transition"
        >
          {submitting ? "Submitting..." : "Submit Permission Request"}
        </button>
      </form>

      {/* Permission Request History */}
      <div className="bg-white border border-slate-200 rounded-xl p-5">
        <h2 className="text-sm font-semibold text-slate-900 mb-3">
          My Permission Requests
        </h2>
        {loading ? (
          <p className="text-sm text-slate-500">Loading permissions...</p>
        ) : requests.length === 0 ? (
          <p className="text-sm text-slate-500">No permission requests yet.</p>
        ) : (
          <ul className="divide-y divide-slate-100 text-sm">
            {requests.map((r) => (
              <li
                key={r.id}
                className="py-2.5 flex items-start justify-between gap-3"
              >
                <div>
                  <p className="font-medium text-slate-900">
                    {formatType(r.permission_type)}
                  </p>
                  <p className="text-xs text-slate-500">
                    {r.request_date} · {r.start_time?.slice(0, 5)}
                    {r.end_time ? ` – ${r.end_time.slice(0, 5)}` : ""}
                  </p>
                  {r.reason && (
                    <p className="text-xs text-slate-400 mt-0.5">{r.reason}</p>
                  )}
                </div>
                <span
                  className={`px-2 py-0.5 text-xs rounded-full capitalize shrink-0 ${
                    r.status === "approved"
                      ? "bg-emerald-50 text-emerald-700"
                      : r.status === "rejected"
                      ? "bg-red-50 text-red-700"
                      : "bg-amber-50 text-amber-700"
                  }`}
                >
                  {r.status}
                </span>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
