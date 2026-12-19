import { useEffect, useState } from "react";
import { Check, X } from "lucide-react";
import api from "../api/client";

export default function HRPanel({ flash }) {
  const [requests, setRequests] = useState([]);
  const [permissions, setPermissions] = useState([]);
  const [leaveTypes, setLeaveTypes] = useState([]);

  const load = async () => {
    try {
      const [lr, lt, pr] = await Promise.all([
        api.get("/leaves/company"),
        api.get("/leaves/types"),
        api.get("/permissions/company"),
      ]);
      setRequests(lr.data);
      setLeaveTypes(lt.data);
      setPermissions(pr.data);
    } catch {
      flash("Could not load company approval requests.", true);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleReviewLeave = async (id, status) => {
    try {
      await api.patch(`/leaves/${id}/review`, {
        status,
        approver_note: `Reviewed as ${status} via HR Portal`,
      });
      flash(`Leave request ${status}.`);
      load();
    } catch (err) {
      flash(err.response?.data?.detail || "Action failed.", true);
    }
  };

  const handleReviewPermission = async (id, status) => {
    try {
      await api.patch(`/permissions/${id}/review`, { status });
      flash(`Permission request ${status}.`);
      load();
    } catch (err) {
      flash(err.response?.data?.detail || "Action failed.", true);
    }
  };

  const getTypeName = (id) =>
    leaveTypes.find((t) => t.id === id)?.name || "Leave";

  const formatPermType = (type) =>
    (type || "").replaceAll("_", " ").replace(/\b\w/g, (c) => c.toUpperCase());

  const badgeClass = (status) =>
    status === "approved"
      ? "bg-emerald-50 text-emerald-700"
      : status === "rejected"
      ? "bg-red-50 text-red-700"
      : "bg-amber-50 text-amber-700";

  return (
    <div className="space-y-6">
      {/* Leave Requests */}
      <div className="bg-white border border-slate-200 rounded-xl p-5">
        <h2 className="text-sm font-semibold text-slate-900 mb-4">
          Company Leave Requests (HR / Manager)
        </h2>
        {requests.length === 0 ? (
          <p className="text-sm text-slate-500">No leave requests found.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-xs uppercase text-slate-500 border-b border-slate-200">
                <tr>
                  <th className="py-2 pr-4">Type</th>
                  <th className="py-2 pr-4">Dates</th>
                  <th className="py-2 pr-4">Reason</th>
                  <th className="py-2 pr-4">Status</th>
                  <th className="py-2">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {requests.map((r) => (
                  <tr key={r.id}>
                    <td className="py-3 pr-4 font-medium text-slate-900">
                      {getTypeName(r.leave_type_id)}
                    </td>
                    <td className="py-3 pr-4 text-slate-600">
                      {r.start_date} → {r.end_date}
                    </td>
                    <td className="py-3 pr-4 text-slate-600">{r.reason}</td>
                    <td className="py-3 pr-4">
                      <span
                        className={`px-2 py-0.5 text-xs rounded-full capitalize ${badgeClass(
                          r.status
                        )}`}
                      >
                        {r.status}
                      </span>
                    </td>
                    <td className="py-3">
                      {r.status === "pending" ? (
                        <div className="flex gap-2">
                          <button
                            onClick={() => handleReviewLeave(r.id, "approved")}
                            className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-medium bg-emerald-600 text-white rounded-md hover:bg-emerald-700"
                          >
                            <Check className="w-3.5 h-3.5" /> Approve
                          </button>
                          <button
                            onClick={() => handleReviewLeave(r.id, "rejected")}
                            className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-medium bg-red-600 text-white rounded-md hover:bg-red-700"
                          >
                            <X className="w-3.5 h-3.5" /> Reject
                          </button>
                        </div>
                      ) : (
                        <span className="text-xs text-slate-400">Reviewed</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Permission Requests */}
      <div className="bg-white border border-slate-200 rounded-xl p-5">
        <h2 className="text-sm font-semibold text-slate-900 mb-4">
          Company Permission Requests (HR / Manager)
        </h2>
        {permissions.length === 0 ? (
          <p className="text-sm text-slate-500">
            No permission requests found.
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-xs uppercase text-slate-500 border-b border-slate-200">
                <tr>
                  <th className="py-2 pr-4">Type</th>
                  <th className="py-2 pr-4">Date &amp; Time</th>
                  <th className="py-2 pr-4">Reason</th>
                  <th className="py-2 pr-4">Status</th>
                  <th className="py-2">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {permissions.map((p) => (
                  <tr key={p.id}>
                    <td className="py-3 pr-4 font-medium text-slate-900">
                      {formatPermType(p.permission_type)}
                    </td>
                    <td className="py-3 pr-4 text-slate-600">
                      {p.request_date} · {p.start_time?.slice(0, 5)}
                      {p.end_time ? ` – ${p.end_time.slice(0, 5)}` : ""}
                    </td>
                    <td className="py-3 pr-4 text-slate-600">{p.reason}</td>
                    <td className="py-3 pr-4">
                      <span
                        className={`px-2 py-0.5 text-xs rounded-full capitalize ${badgeClass(
                          p.status
                        )}`}
                      >
                        {p.status}
                      </span>
                    </td>
                    <td className="py-3">
                      {p.status === "pending" ? (
                        <div className="flex gap-2">
                          <button
                            onClick={() =>
                              handleReviewPermission(p.id, "approved")
                            }
                            className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-medium bg-emerald-600 text-white rounded-md hover:bg-emerald-700"
                          >
                            <Check className="w-3.5 h-3.5" /> Approve
                          </button>
                          <button
                            onClick={() =>
                              handleReviewPermission(p.id, "rejected")
                            }
                            className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-medium bg-red-600 text-white rounded-md hover:bg-red-700"
                          >
                            <X className="w-3.5 h-3.5" /> Reject
                          </button>
                        </div>
                      ) : (
                        <span className="text-xs text-slate-400">Reviewed</span>
                      )}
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
