import { useEffect, useState } from "react";
import {
  Award,
  CalendarDays,
  ClipboardCheck,
  Clock,
  HeartPulse,
  LogOut,
  Timer,
  Trophy,
} from "lucide-react";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";
import HRPanel from "../components/HRPanel";
import SuperAdminPanel from "../components/SuperAdminPanel";
import AttendanceTab from "../components/AttendanceTab";
import PermissionsTab from "../components/PermissionsTab";

export default function Dashboard() {
  const { user, logout } = useAuth();
  const isHR = ["hr", "company_admin", "manager"].includes(user?.role);
  const isSuperAdmin = user?.role === "super_admin";

  const [tab, setTab] = useState("wellness");

  // Wellness state
  const [goals, setGoals] = useState([]);
  const [logs, setLogs] = useState([]);
  const [challenges, setChallenges] = useState([]);
  const [logForm, setLogForm] = useState({
    log_date: new Date().toISOString().slice(0, 10),
    metric: "steps",
    value: "",
  });

  // Leaves state
  const [leaveTypes, setLeaveTypes] = useState([]);
  const [balances, setBalances] = useState([]);
  const [myLeaves, setMyLeaves] = useState([]);
  const [leaveForm, setLeaveForm] = useState({
    leave_type_id: "",
    start_date: "",
    end_date: "",
    reason: "",
  });

  // Awards state
  const [tiers, setTiers] = useState([]);
  const [myAwards, setMyAwards] = useState([]);

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const flash = (msg, isErr = false) => {
    setMessage(isErr ? "" : msg);
    setError(isErr ? msg : "");
    setTimeout(() => {
      setMessage("");
      setError("");
    }, 3500);
  };

  const loadData = async () => {
    if (isSuperAdmin) return;
    try {
      const [g, l, c, lt, lb, lr, t, a] = await Promise.all([
        api.get("/wellness/goals"),
        api.get("/wellness/logs/me"),
        api.get("/wellness/challenges"),
        api.get("/leaves/types"),
        api.get("/leaves/balances/me"),
        api.get("/leaves/me"),
        api.get("/awards/tiers"),
        api.get("/awards/me"),
      ]);
      setGoals(g.data);
      setLogs(l.data);
      setChallenges(c.data);
      setLeaveTypes(lt.data);
      setBalances(lb.data);
      setMyLeaves(lr.data);
      setTiers(t.data);
      setMyAwards(a.data);
      if (lt.data.length > 0 && !leaveForm.leave_type_id) {
        setLeaveForm((prev) => ({ ...prev, leave_type_id: lt.data[0].id }));
      }
    } catch {
      flash("Could not load some dashboard data.", true);
    }
  };

  useEffect(() => {
    loadData();
  }, [user]);

  const handleLogWellness = async (e) => {
    e.preventDefault();
    try {
      await api.post("/wellness/logs", {
        ...logForm,
        value: Number(logForm.value),
        source: "manual",
      });
      setLogForm((prev) => ({ ...prev, value: "" }));
      flash("Wellness log saved.");
      loadData();
    } catch (err) {
      flash(err.response?.data?.detail || "Failed to save log.", true);
    }
  };

  const handleJoinChallenge = async (challengeId) => {
    try {
      await api.post(`/wellness/challenges/${challengeId}/join`);
      flash("Joined challenge!");
    } catch (err) {
      flash(err.response?.data?.detail || "Could not join challenge.", true);
    }
  };

  const handleApplyLeave = async (e) => {
    e.preventDefault();
    try {
      await api.post("/leaves/apply", leaveForm);
      setLeaveForm((prev) => ({
        ...prev,
        start_date: "",
        end_date: "",
        reason: "",
      }));
      flash("Leave request submitted.");
      loadData();
    } catch (err) {
      flash(err.response?.data?.detail || "Failed to apply leave.", true);
    }
  };

  const getLeaveTypeName = (id) =>
    leaveTypes.find((t) => t.id === id)?.name || "Leave";

  const getTierName = (id) => tiers.find((t) => t.id === id)?.name || "Award";

  const tabs = [
    { id: "wellness", label: "Wellness", icon: HeartPulse },
    { id: "attendance", label: "Attendance", icon: Clock },
    { id: "leaves", label: "Leaves", icon: CalendarDays },
    { id: "permissions", label: "Permissions", icon: Timer },
    { id: "awards", label: "Awards", icon: Award },
    ...(isHR
      ? [{ id: "hr", label: "HR Approvals", icon: ClipboardCheck }]
      : []),
  ];

  return (
    <div className="min-h-screen bg-slate-50">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 px-6 py-4 flex items-center justify-between">
        <div>
          <h1 className="text-base font-semibold text-slate-900">
            Employee Wellness & HR Portal
          </h1>
          <p className="text-xs text-slate-500">
            {user?.full_name || user?.email} ·{" "}
            <span className="capitalize">{user?.role?.replace("_", " ")}</span>
          </p>
        </div>
        <button
          onClick={logout}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 text-sm text-slate-700 border border-slate-300 rounded-lg hover:bg-slate-100 transition"
        >
          <LogOut className="w-4 h-4" />
          Logout
        </button>
      </header>

      <main className="max-w-5xl mx-auto p-6 space-y-6">
        {/* Notifications */}
        {message && (
          <div className="p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-sm text-emerald-700">
            {message}
          </div>
        )}
        {error && (
          <div className="p-3 rounded-lg bg-red-50 border border-red-200 text-sm text-red-700">
            {error}
          </div>
        )}

        {/* Super Admin View */}
        {isSuperAdmin ? (
          <SuperAdminPanel flash={flash} />
        ) : (
          <>
            {/* Navigation Tabs */}
            <div className="flex gap-2 border-b border-slate-200 overflow-x-auto">
              {tabs.map(({ id, label, icon: Icon }) => (
                <button
                  key={id}
                  onClick={() => setTab(id)}
                  className={`inline-flex items-center gap-2 px-4 py-2.5 text-sm font-medium border-b-2 whitespace-nowrap transition ${
                    tab === id
                      ? "border-slate-900 text-slate-900"
                      : "border-transparent text-slate-500 hover:text-slate-700"
                  }`}
                >
                  <Icon className="w-4 h-4" />
                  {label}
                </button>
              ))}
            </div>

            {/* WELLNESS TAB */}
            {tab === "wellness" && (
              <div className="space-y-6">
                {/* Active Goals */}
                <section className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                  {goals.map((g) => (
                    <div
                      key={g.id}
                      className="bg-white border border-slate-200 rounded-xl p-4"
                    >
                      <p className="text-xs uppercase tracking-wide text-slate-500">
                        {g.metric.replace("_", " ")}
                      </p>
                      <p className="text-lg font-semibold text-slate-900 mt-1">
                        {g.target_value}{" "}
                        <span className="text-xs font-normal text-slate-500">
                          {g.unit}
                        </span>
                      </p>
                    </div>
                  ))}
                </section>

                <div className="grid md:grid-cols-2 gap-6">
                  {/* Log Wellness Form */}
                  <form
                    onSubmit={handleLogWellness}
                    className="bg-white border border-slate-200 rounded-xl p-5 space-y-4"
                  >
                    <h2 className="text-sm font-semibold text-slate-900">
                      Log Daily Activity
                    </h2>
                    <div className="grid grid-cols-2 gap-3">
                      <div>
                        <label className="block text-xs text-slate-600 mb-1">
                          Date
                        </label>
                        <input
                          type="date"
                          required
                          value={logForm.log_date}
                          onChange={(e) =>
                            setLogForm({ ...logForm, log_date: e.target.value })
                          }
                          className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                        />
                      </div>
                      <div>
                        <label className="block text-xs text-slate-600 mb-1">
                          Metric
                        </label>
                        <select
                          value={logForm.metric}
                          onChange={(e) =>
                            setLogForm({ ...logForm, metric: e.target.value })
                          }
                          className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
                        >
                          <option value="steps">Steps</option>
                          <option value="sleep_hours">Sleep (hours)</option>
                          <option value="water_ml">Water (ml)</option>
                          <option value="workout_kcal">Workout (kcal)</option>
                          <option value="meal_breakfast">Breakfast</option>
                          <option value="meal_lunch">Lunch</option>
                          <option value="meal_dinner">Dinner</option>
                        </select>
                      </div>
                    </div>
                    <div>
                      <label className="block text-xs text-slate-600 mb-1">
                        Value
                      </label>
                      <input
                        type="number"
                        step="any"
                        required
                        min="0.1"
                        placeholder="e.g. 6500"
                        value={logForm.value}
                        onChange={(e) =>
                          setLogForm({ ...logForm, value: e.target.value })
                        }
                        className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                      />
                    </div>
                    <button
                      type="submit"
                      className="w-full py-2 bg-slate-900 text-white rounded-lg text-sm font-medium hover:bg-slate-800 transition"
                    >
                      Save Log
                    </button>
                  </form>

                  {/* Recent Logs */}
                  <div className="bg-white border border-slate-200 rounded-xl p-5">
                    <h2 className="text-sm font-semibold text-slate-900 mb-3">
                      Recent Logs
                    </h2>
                    {logs.length === 0 ? (
                      <p className="text-sm text-slate-500">No logs yet.</p>
                    ) : (
                      <ul className="divide-y divide-slate-100 text-sm">
                        {logs.slice(0, 6).map((l) => (
                          <li
                            key={l.id}
                            className="py-2 flex items-center justify-between"
                          >
                            <span className="capitalize text-slate-700">
                              {l.metric} ·{" "}
                              <span className="text-slate-400">
                                {l.log_date}
                              </span>
                            </span>
                            <span className="font-medium text-slate-900">
                              {l.value}
                            </span>
                          </li>
                        ))}
                      </ul>
                    )}
                  </div>
                </div>

                {/* Challenges */}
                <div className="bg-white border border-slate-200 rounded-xl p-5">
                  <h2 className="text-sm font-semibold text-slate-900 mb-3 flex items-center gap-2">
                    <Trophy className="w-4 h-4 text-amber-500" />
                    Active Challenges
                  </h2>
                  {challenges.length === 0 ? (
                    <p className="text-sm text-slate-500">
                      No active challenges.
                    </p>
                  ) : (
                    <div className="grid sm:grid-cols-2 gap-4">
                      {challenges.map((ch) => (
                        <div
                          key={ch.id}
                          className="border border-slate-200 rounded-lg p-4 flex flex-col justify-between gap-3"
                        >
                          <div>
                            <h3 className="text-sm font-medium text-slate-900">
                              {ch.title}
                            </h3>
                            <p className="text-xs text-slate-500 mt-1">
                              {ch.description}
                            </p>
                            <p className="text-xs text-slate-400 mt-2">
                              {ch.start_date} to {ch.end_date}
                            </p>
                          </div>
                          <button
                            onClick={() => handleJoinChallenge(ch.id)}
                            className="self-start px-3 py-1.5 text-xs font-medium bg-slate-900 text-white rounded-lg hover:bg-slate-800 transition"
                          >
                            Join Challenge
                          </button>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            )}

            {/* ATTENDANCE TAB */}
            {tab === "attendance" && <AttendanceTab flash={flash} />}

            {/* LEAVES TAB */}
            {tab === "leaves" && (
              <div className="space-y-6">
                {/* Balances */}
                <section className="grid grid-cols-2 sm:grid-cols-3 gap-4">
                  {balances.map((b) => (
                    <div
                      key={b.id}
                      className="bg-white border border-slate-200 rounded-xl p-4"
                    >
                      <p className="text-xs text-slate-500">
                        {getLeaveTypeName(b.leave_type_id)} ({b.year})
                      </p>
                      <p className="text-2xl font-semibold text-slate-900 mt-1">
                        {b.remaining_days}{" "}
                        <span className="text-xs font-normal text-slate-500">
                          days left
                        </span>
                      </p>
                    </div>
                  ))}
                </section>

                <div className="grid md:grid-cols-2 gap-6">
                  {/* Apply Form */}
                  <form
                    onSubmit={handleApplyLeave}
                    className="bg-white border border-slate-200 rounded-xl p-5 space-y-4"
                  >
                    <h2 className="text-sm font-semibold text-slate-900">
                      Apply for Leave
                    </h2>
                    <div>
                      <label className="block text-xs text-slate-600 mb-1">
                        Leave Type
                      </label>
                      <select
                        value={leaveForm.leave_type_id}
                        onChange={(e) =>
                          setLeaveForm({
                            ...leaveForm,
                            leave_type_id: e.target.value,
                          })
                        }
                        className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
                      >
                        {leaveTypes.map((lt) => (
                          <option key={lt.id} value={lt.id}>
                            {lt.name}
                          </option>
                        ))}
                      </select>
                    </div>
                    <div className="grid grid-cols-2 gap-3">
                      <div>
                        <label className="block text-xs text-slate-600 mb-1">
                          Start Date
                        </label>
                        <input
                          type="date"
                          required
                          value={leaveForm.start_date}
                          onChange={(e) =>
                            setLeaveForm({
                              ...leaveForm,
                              start_date: e.target.value,
                            })
                          }
                          className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                        />
                      </div>
                      <div>
                        <label className="block text-xs text-slate-600 mb-1">
                          End Date
                        </label>
                        <input
                          type="date"
                          required
                          value={leaveForm.end_date}
                          onChange={(e) =>
                            setLeaveForm({
                              ...leaveForm,
                              end_date: e.target.value,
                            })
                          }
                          className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                        />
                      </div>
                    </div>
                    <div>
                      <label className="block text-xs text-slate-600 mb-1">
                        Reason
                      </label>
                      <textarea
                        required
                        rows={2}
                        value={leaveForm.reason}
                        onChange={(e) =>
                          setLeaveForm({ ...leaveForm, reason: e.target.value })
                        }
                        placeholder="Personal work, doctor visit, etc."
                        className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                      />
                    </div>
                    <button
                      type="submit"
                      className="w-full py-2 bg-slate-900 text-white rounded-lg text-sm font-medium hover:bg-slate-800 transition"
                    >
                      Submit Request
                    </button>
                  </form>

                  {/* History */}
                  <div className="bg-white border border-slate-200 rounded-xl p-5">
                    <h2 className="text-sm font-semibold text-slate-900 mb-3">
                      My Leave Requests
                    </h2>
                    {myLeaves.length === 0 ? (
                      <p className="text-sm text-slate-500">No requests yet.</p>
                    ) : (
                      <ul className="divide-y divide-slate-100 text-sm">
                        {myLeaves.map((r) => (
                          <li
                            key={r.id}
                            className="py-2.5 flex items-center justify-between"
                          >
                            <div>
                              <p className="font-medium text-slate-900">
                                {getLeaveTypeName(r.leave_type_id)}
                              </p>
                              <p className="text-xs text-slate-500">
                                {r.start_date} to {r.end_date}
                              </p>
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
              </div>
            )}

            {/* PERMISSIONS TAB */}
            {tab === "permissions" && <PermissionsTab flash={flash} />}

            {/* AWARDS TAB */}
            {tab === "awards" && (
              <div className="bg-white border border-slate-200 rounded-xl p-5">
                <h2 className="text-sm font-semibold text-slate-900 mb-4">
                  My Awards
                </h2>
                {myAwards.length === 0 ? (
                  <p className="text-sm text-slate-500">
                    No awards yet — keep logging your daily wellness goals!
                  </p>
                ) : (
                  <div className="grid sm:grid-cols-2 md:grid-cols-3 gap-4">
                    {myAwards.map((a) => (
                      <div
                        key={a.id}
                        className="border border-slate-200 rounded-lg p-4 flex items-start gap-3"
                      >
                        <div className="p-2 rounded-lg bg-amber-50 text-amber-600">
                          <Award className="w-5 h-5" />
                        </div>
                        <div>
                          <p className="text-sm font-semibold text-slate-900">
                            {getTierName(a.tier_id)}
                          </p>
                          <p className="text-xs text-slate-500 mt-0.5">
                            Period: {a.period_key}
                          </p>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            {/* HR APPROVALS TAB */}
            {tab === "hr" && isHR && <HRPanel flash={flash} />}
          </>
        )}
      </main>
    </div>
  );
}
