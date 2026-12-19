import { useEffect, useState } from "react";
import { Timer } from "lucide-react";
import api from "../api/client";

export default function PermissionsTab({ flash }) {
  const [requests, setRequests] = useState([]);
  const [form, setForm] = useState({
    permission_date: new Date().toISOString().slice(0, 10),
    start_time: "10:00",
    end_time: "11:30",
    reason: "",
  });

  const loadPermissions = async () => {
    try {
      const { data } = await api.get("/permissions/me");
      setRequests(Array.isArray(data) ? data : []);
    } catch {
      flash("Could not load permission requests.", true);
    }
  };

  useEffect(() => {
    loadPermissions();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await api.post("/permissions/apply", form);
      setForm((prev) => ({ ...prev, reason: "" }));
      flash("Permission request submitted.");
      loadPermissions();
    } catch (err) {
      flash(err.response?.data?.detail || "Failed to submit permission.", true);
    }
  };

  return (
    <div className="grid md:grid-cols-2 gap-6">
      {/* Apply Form */}
      <form
        onSubmit={handleSubmit}
        className="bg-white border border-slate-200 rounded-xl p-5 space-y-4"
      >
        <h2 className="text-sm font-semibold text-slate-900 flex items-center gap-2">
          <Timer className="w-4 h-4 text-slate-700" />
          Request Short Permission
        </h2>

        <div>
          <label className="block text-xs text-slate-600 mb-1">Date</label>
          <input
            type="date"
            required
            value={form.permission_date}
            onChange={(e) =>
              setForm({ ...form, permission_date: e.target.value })
            }
            className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
          />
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
              End Time
            </label>
            <input
              type="time"
              required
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
            placeholder="Doctor appointment, bank work, etc."
            className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
          />
        </div>

        <button
          type="submit"
          className="w-full py-2 bg-slate-900 text-white rounded-lg text-sm font-medium hover:bg-slate-800 transition"
        >
          Submit Permission
        </button>
      </form>

      {/* Request History */}
      <div className="bg-white border border-slate-200 rounded-xl p-5">
        <h2 className="text-sm font-semibold text-slate-900 mb-3">
          My Permission Requests
        </h2>
        {requests.length === 0 ? (
          <p className="text-sm text-slate-500">No permission requests yet.</p>
        ) : (
          <ul className="divide-y divide-slate-100 text-sm">
            {requests.map((r) => (
              <li
                key={r.id}
                className="py-2.5 flex items-center justify-between"
              >
                <div>
                  <p className="font-medium text-slate-900">
                    {r.permission_date} · {r.start_time} – {r.end_time}
                  </p>
                  <p className="text-xs text-slate-500">{r.reason}</p>
                </div>
                <span
                  className={`px-2 py-0.5 text-xs rounded-full capitalize ${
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
