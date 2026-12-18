import { useEffect, useState } from "react";
import { Building2 } from "lucide-react";
import api from "../api/client";

export default function SuperAdminPanel({ flash }) {
  const [companies, setCompanies] = useState([]);

  const load = async () => {
    try {
      const { data } = await api.get("/super-admin/companies");
      setCompanies(data);
    } catch {
      flash("Could not load companies.", true);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const toggleStatus = async (company) => {
    const nextStatus = company.status === "active" ? "suspended" : "active";
    try {
      await api.patch(`/super-admin/companies/${company.id}/status`, {
        status: nextStatus,
      });
      flash(`${company.name} is now ${nextStatus}.`);
      load();
    } catch (err) {
      flash(err.response?.data?.detail || "Status update failed.", true);
    }
  };

  return (
    <div className="bg-white border border-slate-200 rounded-xl p-5">
      <h2 className="text-sm font-semibold text-slate-900 mb-4 flex items-center gap-2">
        <Building2 className="w-4 h-4 text-slate-700" />
        Registered Tenant Companies
      </h2>
      {companies.length === 0 ? (
        <p className="text-sm text-slate-500">No companies found.</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="text-xs uppercase text-slate-500 border-b border-slate-200">
              <tr>
                <th className="py-2 pr-4">Company</th>
                <th className="py-2 pr-4">Status</th>
                <th className="py-2">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {companies.map((c) => (
                <tr key={c.id}>
                  <td className="py-3 pr-4 font-medium text-slate-900">
                    {c.name}
                  </td>
                  <td className="py-3 pr-4">
                    <span
                      className={`px-2 py-0.5 text-xs rounded-full capitalize ${
                        c.status === "active"
                          ? "bg-emerald-50 text-emerald-700"
                          : "bg-red-50 text-red-700"
                      }`}
                    >
                      {c.status}
                    </span>
                  </td>
                  <td className="py-3">
                    <button
                      onClick={() => toggleStatus(c)}
                      className="px-3 py-1 text-xs font-medium border border-slate-300 rounded-md hover:bg-slate-100"
                    >
                      {c.status === "active" ? "Suspend" : "Activate"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
