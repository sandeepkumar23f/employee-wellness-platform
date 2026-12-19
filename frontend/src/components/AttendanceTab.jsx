import { useEffect, useState } from "react";
import { Clock, LogIn, LogOut as LogOutIcon } from "lucide-react";
import api from "../api/client";

export default function AttendanceTab({ flash }) {
  const [logs, setLogs] = useState([]);
  const [busy, setBusy] = useState(false);

  const loadAttendance = async () => {
    try {
      const { data } = await api.get("/attendance/me");
      setLogs(Array.isArray(data) ? data : []);
    } catch {
      flash("Could not load attendance logs.", true);
    }
  };

  useEffect(() => {
    loadAttendance();
  }, []);

  const handleCheckIn = async () => {
    setBusy(true);
    try {
      await api.post("/attendance/check-in");
      flash("Checked in successfully.");
      loadAttendance();
    } catch (err) {
      flash(err.response?.data?.detail || "Check-in failed.", true);
    } finally {
      setBusy(false);
    }
  };

  const handleCheckOut = async () => {
    setBusy(true);
    try {
      await api.post("/attendance/check-out");
      flash("Checked out successfully.");
      loadAttendance();
    } catch (err) {
      flash(err.response?.data?.detail || "Check-out failed.", true);
    } finally {
      setBusy(false);
    }
  };

  const formatTime = (iso) => {
    if (!iso) return "—";
    return new Date(iso).toLocaleString();
  };

  return (
    <div className="space-y-6">
      {/* Action Card */}
      <div className="bg-white border border-slate-200 rounded-xl p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-sm font-semibold text-slate-900 flex items-center gap-2">
            <Clock className="w-4 h-4 text-slate-700" />
            Daily Attendance
          </h2>
          <p className="text-xs text-slate-500 mt-1">
            Record your shift check-in and check-out times.
          </p>
        </div>
        <div className="flex gap-3">
          <button
            disabled={busy}
            onClick={handleCheckIn}
            className="inline-flex items-center gap-1.5 px-4 py-2 bg-emerald-600 text-white rounded-lg text-sm font-medium hover:bg-emerald-700 disabled:opacity-50 transition"
          >
            <LogIn className="w-4 h-4" />
            Check In
          </button>
          <button
            disabled={busy}
            onClick={handleCheckOut}
            className="inline-flex items-center gap-1.5 px-4 py-2 bg-slate-900 text-white rounded-lg text-sm font-medium hover:bg-slate-800 disabled:opacity-50 transition"
          >
            <LogOutIcon className="w-4 h-4" />
            Check Out
          </button>
        </div>
      </div>

      {/* History Table */}
      <div className="bg-white border border-slate-200 rounded-xl p-5">
        <h3 className="text-sm font-semibold text-slate-900 mb-3">
          Attendance History
        </h3>
        {logs.length === 0 ? (
          <p className="text-sm text-slate-500">No attendance records yet.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-xs uppercase text-slate-500 border-b border-slate-200">
                <tr>
                  <th className="py-2 pr-4">Check In</th>
                  <th className="py-2 pr-4">Check Out</th>
                  <th className="py-2">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {logs.map((row) => (
                  <tr key={row.id}>
                    <td className="py-3 pr-4 text-slate-700">
                      {formatTime(row.check_in_at || row.check_in)}
                    </td>
                    <td className="py-3 pr-4 text-slate-700">
                      {formatTime(row.check_out_at || row.check_out)}
                    </td>
                    <td className="py-3">
                      <span
                        className={`px-2 py-0.5 text-xs rounded-full ${
                          row.check_out_at || row.check_out
                            ? "bg-slate-100 text-slate-700"
                            : "bg-emerald-50 text-emerald-700"
                        }`}
                      >
                        {row.check_out_at || row.check_out
                          ? "Completed"
                          : "Active"}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
