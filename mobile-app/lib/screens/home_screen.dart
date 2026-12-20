import 'dart:convert';
import 'package:flutter/material.dart';
import '../api_service.dart';
import 'login_screen.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  int _tab = 0;

  @override
  Widget build(BuildContext context) {
    final pages = [
      const AttendanceTab(),
      const LeavesPermissionsTab(),
      const WellnessAwardsTab(),
    ];
    final titles = ['Attendance', 'Leaves & Permissions', 'Wellness & Awards'];

    return Scaffold(
      appBar: AppBar(
        title: Text(titles[_tab]),
        actions: [
          IconButton(
            icon: const Icon(Icons.logout),
            tooltip: 'Logout',
            onPressed: () async {
              await ApiService.logout();
              if (!mounted) return;
              Navigator.pushReplacement(
                context,
                MaterialPageRoute(builder: (_) => const LoginScreen()),
              );
            },
          ),
        ],
      ),
      body: pages[_tab],
      bottomNavigationBar: NavigationBar(
        selectedIndex: _tab,
        onDestinationSelected: (i) => setState(() => _tab = i),
        destinations: const [
          NavigationDestination(
              icon: Icon(Icons.access_time), label: 'Attendance'),
          NavigationDestination(
              icon: Icon(Icons.event_note), label: 'Requests'),
          NavigationDestination(
              icon: Icon(Icons.emoji_events), label: 'Wellness'),
        ],
      ),
    );
  }
}

// ── Tab 1: Attendance ────────────────────────────────────────────────────────
class AttendanceTab extends StatefulWidget {
  const AttendanceTab({super.key});
  @override
  State<AttendanceTab> createState() => _AttendanceTabState();
}

class _AttendanceTabState extends State<AttendanceTab> {
  List<dynamic> _logs = [];
  bool _loading = true;

  Future<void> _load() async {
    setState(() => _loading = true);
    final resp = await ApiService.get('/attendance/me');
    if (resp.statusCode == 200) {
      setState(() => _logs = jsonDecode(resp.body));
    }
    setState(() => _loading = false);
  }

  Future<void> _punch(String endpoint) async {
    final resp = await ApiService.post(endpoint, {});
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(
          resp.statusCode < 300
              ? 'Recorded successfully!'
              : jsonDecode(resp.body)['detail'] ?? 'Action failed',
        ),
      ),
    );
    _load();
  }

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) return const Center(child: CircularProgressIndicator());
    return RefreshIndicator(
      onRefresh: _load,
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Row(
            children: [
              Expanded(
                child: FilledButton.icon(
                  onPressed: () => _punch('/attendance/check-in'),
                  icon: const Icon(Icons.login),
                  label: const Text('Check In'),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: OutlinedButton.icon(
                  onPressed: () => _punch('/attendance/check-out'),
                  icon: const Icon(Icons.logout),
                  label: const Text('Check Out'),
                ),
              ),
            ],
          ),
          const SizedBox(height: 20),
          Text('Recent Attendance',
              style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          if (_logs.isEmpty)
            const Text('No attendance records yet.')
          else
            ..._logs.map((r) => Card(
                  child: ListTile(
                    title: Text(
                        '${r['work_date'] ?? ''} — ${(r['status'] ?? '').toString().toUpperCase()}'),
                    subtitle: Text(
                      'In: ${r['check_in_time'] ?? '-'}  |  Out: ${r['check_out_time'] ?? '-'}',
                    ),
                  ),
                )),
        ],
      ),
    );
  }
}

// ── Tab 2: Leaves & Permissions ──────────────────────────────────────────────
class LeavesPermissionsTab extends StatefulWidget {
  const LeavesPermissionsTab({super.key});
  @override
  State<LeavesPermissionsTab> createState() => _LeavesPermissionsTabState();
}

class _LeavesPermissionsTabState extends State<LeavesPermissionsTab> {
  List<dynamic> _balances = [];
  List<dynamic> _leaves = [];
  List<dynamic> _perms = [];
  bool _loading = true;

  Future<void> _load() async {
    setState(() => _loading = true);
    final b = await ApiService.get('/leaves/balances/me');
    final l = await ApiService.get('/leaves/me');
    final p = await ApiService.get('/permissions/me');
    if (mounted) {
      setState(() {
        if (b.statusCode == 200) _balances = jsonDecode(b.body);
        if (l.statusCode == 200) _leaves = jsonDecode(l.body);
        if (p.statusCode == 200) _perms = jsonDecode(p.body);
        _loading = false;
      });
    }
  }

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) return const Center(child: CircularProgressIndicator());
    return RefreshIndicator(
      onRefresh: _load,
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Text('Leave Balances',
              style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          if (_balances.isEmpty)
            const Text('No leave balances assigned.')
          else
            ..._balances.map((b) => Card(
                  child: ListTile(
                    title: Text('Year ${b['year']}'),
                    trailing: Text('${b['remaining_days']} days left',
                        style: const TextStyle(fontWeight: FontWeight.bold)),
                  ),
                )),
          const SizedBox(height: 16),
          Text('My Leave Requests',
              style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          if (_leaves.isEmpty)
            const Text('No leave requests.')
          else
            ..._leaves.map((l) => Card(
                  child: ListTile(
                    title: Text('${l['start_date']} → ${l['end_date']}'),
                    subtitle: Text(l['reason'] ?? ''),
                    trailing: Chip(label: Text((l['status'] ?? '').toString())),
                  ),
                )),
          const SizedBox(height: 16),
          Text('My Permissions',
              style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          if (_perms.isEmpty)
            const Text('No permission requests.')
          else
            ..._perms.map((p) => Card(
                  child: ListTile(
                    title: Text(
                        '${p['permission_type']} (${p['request_date']})'),
                    subtitle: Text(p['reason'] ?? ''),
                    trailing: Chip(label: Text((p['status'] ?? '').toString())),
                  ),
                )),
        ],
      ),
    );
  }
}

// ── Tab 3: Wellness & Awards ─────────────────────────────────────────────────
class WellnessAwardsTab extends StatefulWidget {
  const WellnessAwardsTab({super.key});
  @override
  State<WellnessAwardsTab> createState() => _WellnessAwardsTabState();
}

class _WellnessAwardsTabState extends State<WellnessAwardsTab> {
  List<dynamic> _goals = [];
  List<dynamic> _awards = [];
  final _valueCtrl = TextEditingController(text: '5000');
  String _metric = 'steps';
  bool _loading = true;

  Future<void> _load() async {
    setState(() => _loading = true);
    final g = await ApiService.get('/wellness/goals');
    final a = await ApiService.get('/awards/me');
    if (mounted) {
      setState(() {
        if (g.statusCode == 200) _goals = jsonDecode(g.body);
        if (a.statusCode == 200) _awards = jsonDecode(a.body);
        _loading = false;
      });
    }
  }

  Future<void> _logActivity() async {
    final today = DateTime.now().toIso8601String().split('T')[0];
    final resp = await ApiService.post('/wellness/logs', {
      'log_date': today,
      'metric': _metric,
      'value': double.tryParse(_valueCtrl.text) ?? 0,
      'source': 'manual',
    });
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(
          resp.statusCode < 300 ? 'Logged $_metric!' : 'Failed to log activity',
        ),
      ),
    );
    _load();
  }

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) return const Center(child: CircularProgressIndicator());
    return RefreshIndicator(
      onRefresh: _load,
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(12),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text('Quick Daily Log',
                      style: Theme.of(context).textTheme.titleMedium),
                  const SizedBox(height: 10),
                  DropdownButtonFormField<String>(
                    value: _metric,
                    decoration:
                        const InputDecoration(border: OutlineInputBorder()),
                    items: const [
                      DropdownMenuItem(value: 'steps', child: Text('Steps')),
                      DropdownMenuItem(
                          value: 'sleep_hours', child: Text('Sleep (hours)')),
                      DropdownMenuItem(
                          value: 'water_ml', child: Text('Water (ml)')),
                      DropdownMenuItem(
                          value: 'workout_kcal', child: Text('Workout (kcal)')),
                    ],
                    onChanged: (v) => setState(() => _metric = v ?? 'steps'),
                  ),
                  const SizedBox(height: 10),
                  TextField(
                    controller: _valueCtrl,
                    keyboardType: TextInputType.number,
                    decoration: const InputDecoration(
                      labelText: 'Value',
                      border: OutlineInputBorder(),
                    ),
                  ),
                  const SizedBox(height: 10),
                  SizedBox(
                    width: double.infinity,
                    child: FilledButton(
                      onPressed: _logActivity,
                      child: const Text('Log Activity'),
                    ),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 16),
          Text('Active Goals', style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          if (_goals.isEmpty)
            const Text('No active goals yet.')
          else
            ..._goals.map((g) => Card(
                  child: ListTile(
                    title: Text((g['metric'] ?? '').toString().toUpperCase()),
                    trailing: Text('Target: ${g['target_value']}'),
                  ),
                )),
          const SizedBox(height: 16),
          Text('My Awards', style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          if (_awards.isEmpty)
            const Text('No awards earned yet.')
          else
            ..._awards.map((a) => Card(
                  child: ListTile(
                    leading:
                        const Icon(Icons.emoji_events, color: Colors.amber),
                    title: Text('${a['tier_name'] ?? 'Award'}'),
                    subtitle: Text('${a['awarded_on'] ?? ''}'),
                  ),
                )),
        ],
      ),
    );
  }
}
