import { useEffect, useState } from "react";
import { Clock, LogIn, LogOut } from "lucide-react";
import api from "../api/client";

export default function AttendanceTab({ flash }) {
  const [logs, setLogs] = useState([]);
  const [notes, setNotes] = useState("");
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);

  const todayStr = new Date().toISOString().slice(0, 10);
  const todayLog = logs.find((l) => l.work_date === todayStr);

  const loadAttendance = async () => {
    try {
      const res = await api.get("/attendance/me");
      setLogs(res.data);
    } catch {
      flash("Could not load attendance logs.", true);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAttendance();
  }, []);

  const handleCheckIn = async () => {
    setBusy(true);
    try {
      await api.post("/attendance/check-in", { notes: notes.trim() || null });
      setNotes("");
      flash("Checked in for today!");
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
      flash("Checked out for today!");
      loadAttendance();
    } catch (err) {
      flash(err.response?.data?.detail || "Check-out failed.", true);
    } finally {
      setBusy(false);
    }
  };

  const formatTime = (iso) => {
    if (!iso) return "—";
    return new Date(iso).toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  const calcHours = (checkIn, checkOut) => {
    if (!checkIn || !checkOut) return "—";
    const diffMs = new Date(checkOut) - new Date(checkIn);
    if (diffMs <= 0) return "—";
    const hrs = Math.floor(diffMs / 3600000);
    const mins = Math.floor((diffMs % 3600000) / 60000);
    return `${hrs}h ${mins}m`;
  };

  return (
    <div className="space-y-6">
      {/* Today's Check-in / Check-out Card */}
      <section className="bg-white border border-slate-200 rounded-xl p-5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div className="space-y-1">
          <h2 className="text-sm font-semibold text-slate-900 flex items-center gap-2">
            <Clock className="w-4 h-4 text-slate-600" />
            Today&apos;s Attendance ({todayStr})
          </h2>
          {!todayLog ? (
            <p className="text-xs text-slate-500">
              You have not checked in yet today.
            </p>
          ) : (
            <p className="text-xs text-slate-600">
              In: <span className="font-medium">{formatTime(todayLog.check_in)}</span>
              {" · "}
              Out:{" "}
              <span className="font-medium">{formatTime(todayLog.check_out)}</span>
              {todayLog.check_out && (
                <>
                  {" · "}
                  Total:{" "}
                  <span className="font-semibold text-slate-900">
                    {calcHours(todayLog.check_in, todayLog.check_out)}
                  </span>
                </>
              )}
            </p>
          )}
        </div>

        <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-2">
          {!todayLog && (
            <>
              <input
                type="text"
                placeholder="Optional note (e.g. WFH)"
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                className="px-3 py-2 border border-slate-300 rounded-lg text-sm"
              />
              <button
                onClick={handleCheckIn}
                disabled={busy}
                className="inline-flex items-center justify-center gap-1.5 px-4 py-2 bg-emerald-600 text-white rounded-lg text-sm font-medium hover:bg-emerald-700 disabled:opacity-50 transition"
              >
                <LogIn className="w-4 h-4" />
                Check In
              </button>
            </>
          )}

          {todayLog && !todayLog.check_out && (
            <button
              onClick={handleCheckOut}
              disabled={busy}
              className="inline-flex items-center justify-center gap-1.5 px-4 py-2 bg-slate-900 text-white rounded-lg text-sm font-medium hover:bg-slate-800 disabled:opacity-50 transition"
            >
              <LogOut className="w-4 h-4" />
              Check Out
            </button>
          )}

          {todayLog && todayLog.check_out && (
            <span className="inline-flex items-center px-3 py-1.5 rounded-full text-xs font-medium bg-emerald-50 text-emerald-700 border border-emerald-200">
              Completed for today
            </span>
          )}
        </div>
      </section>

      {/* Attendance History */}
      <section className="bg-white border border-slate-200 rounded-xl p-5">
        <h2 className="text-sm font-semibold text-slate-900 mb-3">
          Attendance History
        </h2>
        {loading ? (
          <p className="text-sm text-slate-500">Loading attendance...</p>
        ) : logs.length === 0 ? (
          <p className="text-sm text-slate-500">No attendance records yet.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-xs text-slate-500 border-b border-slate-200">
                <tr>
                  <th className="py-2 pr-4 font-medium">Date</th>
                  <th className="py-2 pr-4 font-medium">Check In</th>
                  <th className="py-2 pr-4 font-medium">Check Out</th>
                  <th className="py-2 pr-4 font-medium">Hours</th>
                  <th className="py-2 pr-4 font-medium">Status</th>
                  <th className="py-2 font-medium">Notes</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {logs.map((row) => (
                  <tr key={row.id}>
                    <td className="py-2.5 pr-4 font-medium text-slate-900">
                      {row.work_date}
                    </td>
                    <td className="py-2.5 pr-4 text-slate-600">
                      {formatTime(row.check_in)}
                    </td>
                    <td className="py-2.5 pr-4 text-slate-600">
                      {formatTime(row.check_out)}
                    </td>
                    <td className="py-2.5 pr-4 text-slate-700 font-medium">
                      {calcHours(row.check_in, row.check_out)}
                    </td>
                    <td className="py-2.5 pr-4">
                      <span className="px-2 py-0.5 text-xs rounded-full capitalize bg-emerald-50 text-emerald-700">
                        {row.status}
                      </span>
                    </td>
                    <td className="py-2.5 text-slate-500">
                      {row.notes || "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
