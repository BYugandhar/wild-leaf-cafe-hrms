import { useEffect, useState } from 'react'
import { api } from './api'
import { LayoutDashboard, Users, Clock3, CalendarDays, Wallet, LogOut, Coffee, Menu, CheckCircle2, Leaf } from 'lucide-react'

type Employee = { id:number; employee_code:string; full_name:string; phone?:string; designation:string; joining_date:string; employment_status:string }
type Dash = { total_employees:number; checked_in_today:number; pending_leaves:number; date:string }

export default function App() {
  const [token, setToken] = useState(localStorage.getItem('wildleaf_token') || '')
  const [email, setEmail] = useState('owner@wildleafcafe.example')
  const [password, setPassword] = useState('ChangeMe-Immediately-123!')
  const [page, setPage] = useState('Dashboard')
  const [dash, setDash] = useState<Dash | null>(null)
  const [employees, setEmployees] = useState<Employee[]>([])
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [showForm, setShowForm] = useState(false)

  async function load() {
    if (!token) return
    try {
      const [d,e] = await Promise.all([api.get('/dashboard'), api.get('/employees')])
      setDash(d.data); setEmployees(e.data); setError('')
    } catch (e:any) { setError(e.response?.data?.detail || 'Could not load data') }
  }
  useEffect(() => { load() }, [token])

  async function login(e: React.FormEvent) {
    e.preventDefault(); setBusy(true); setError('')
    try {
      const body = new URLSearchParams(); body.set('username', email); body.set('password', password)
      const r = await api.post('/auth/login', body, {headers:{'Content-Type':'application/x-www-form-urlencoded'}})
      localStorage.setItem('wildleaf_token', r.data.access_token); setToken(r.data.access_token)
    } catch (e:any) { setError(e.response?.data?.detail || 'Login failed') }
    finally { setBusy(false) }
  }
  function logout() { localStorage.removeItem('wildleaf_token'); setToken(''); setDash(null) }

  if (!token) return <main className="login-shell"><form className="login-card" onSubmit={login}><div className="brand-mark"><Leaf size={27}/></div><p className="eyebrow">WILD LEAF CAFÉ</p><h1>People make<br/>the perfect blend.</h1><p className="muted">Sign in to your staff management portal.</p><label>Email<input type="email" value={email} onChange={e=>setEmail(e.target.value)} required /></label><label>Password<input type="password" value={password} onChange={e=>setPassword(e.target.value)} required /></label>{error && <p className="error">{error}</p>}<button className="primary full" disabled={busy}>{busy?'Signing in…':'Sign in'}</button><small className="muted">Change the bootstrap owner password before using real employee data.</small></form></main>

  const nav = [{name:'Dashboard',icon:LayoutDashboard},{name:'Employees',icon:Users},{name:'Attendance',icon:Clock3},{name:'Shifts',icon:CalendarDays},{name:'Leave',icon:CheckCircle2},{name:'Payroll',icon:Wallet}]
  return <div className="app-shell"><aside className="sidebar"><div className="brand"><div className="brand-mark"><Leaf/></div><div><b>WILD LEAF</b><small>CAFÉ HRMS</small></div></div><div className="nav-label">WORKSPACE</div>{nav.map(n=><button key={n.name} className={`nav-item ${page===n.name?'active':''}`} onClick={()=>setPage(n.name)}><n.icon size={18}/>{n.name}</button>)}<div className="sidebar-bottom"><div className="user-mini"><div className="avatar">WL</div><div><b>Workspace Admin</b><small>Owner account</small></div></div><button className="nav-item" onClick={logout}><LogOut size={18}/>Sign out</button></div></aside><main className="main"><header className="topbar"><div><span className="eyebrow">WILD LEAF CAFÉ / PEOPLE</span><h2>{page}</h2></div><div className="top-right"><span className="today">{new Date().toLocaleDateString('en-IN',{weekday:'short',day:'numeric',month:'short',year:'numeric'})}</span><div className="avatar">WL</div></div></header>{error && <div className="notice">{error}</div>}
  {page==='Dashboard' && <><section className="welcome"><div><span className="eyebrow light">YOUR TEAM, AT A GLANCE</span><h1>Good work starts<br/>with great people.</h1><p>Here’s what’s happening at your café today.</p></div><Coffee size={78} strokeWidth={1}/></section><section className="stats"><Stat label="Active employees" value={dash?.total_employees ?? '—'} icon={<Users/>}/><Stat label="Checked in today" value={dash?.checked_in_today ?? '—'} icon={<Clock3/>}/><Stat label="Pending leave requests" value={dash?.pending_leaves ?? '—'} icon={<CalendarDays/>}/></section><section className="panel"><div className="panel-head"><div><span className="eyebrow">PEOPLE DIRECTORY</span><h3>Team members</h3></div><button className="primary" onClick={()=>setPage('Employees')}>View employees</button></div><EmployeeTable employees={employees.slice(0,5)}/></section></>}
  {page==='Employees' && <section className="panel"><div className="panel-head"><div><span className="eyebrow">YOUR PEOPLE</span><h3>Employee directory</h3><p className="muted">Manage employee records and café roles.</p></div><button className="primary" onClick={()=>setShowForm(!showForm)}>+ Add employee</button></div>{showForm && <EmployeeForm onDone={()=>{setShowForm(false);load()}} onError={setError}/>}<EmployeeTable employees={employees}/></section>}
  {page==='Attendance' && <Attendance onError={setError}/>}
  {page==='Shifts' && <Shifts onError={setError}/>}
  {page==='Leave' && <Leave onError={setError}/>}
  {page==='Payroll' && <Payroll onError={setError}/>}
  <footer>© {new Date().getFullYear()} Wild Leaf Café · HRMS <span>Thoughtfully managing your team.</span></footer></main></div>
}

function Stat({label,value,icon}:{label:string,value:any,icon:any}) { return <div className="stat-card"><div className="stat-icon">{icon}</div><p>{label}</p><strong>{value}</strong></div> }
function EmployeeTable({employees}:{employees:Employee[]}) { return <div className="table-wrap"><table><thead><tr><th>EMPLOYEE</th><th>EMPLOYEE ID</th><th>ROLE</th><th>JOINED</th><th>STATUS</th></tr></thead><tbody>{employees.map(e=><tr key={e.id}><td><b>{e.full_name}</b><small>{e.phone||'—'}</small></td><td>{e.employee_code}</td><td>{e.designation}</td><td>{e.joining_date}</td><td><span className="pill">{e.employment_status}</span></td></tr>)}{employees.length===0 && <tr><td colSpan={5} className="empty">No employees yet. Add your first team member.</td></tr>}</tbody></table></div> }
function EmployeeForm({onDone,onError}:{onDone:()=>void,onError:(s:string)=>void}) {
 const [v,setV]=useState({employee_code:'WL-001',full_name:'',phone:'',designation:'Barista',joining_date:new Date().toISOString().slice(0,10),email:'',temporary_password:'',monthly_basic:'0',monthly_allowances:'0'})
 const change=(k:string,val:string)=>setV(p=>({...p,[k]:val}))
 async function submit(e:React.FormEvent){e.preventDefault();try{await api.post('/employees',{...v,monthly_basic:Number(v.monthly_basic),monthly_allowances:Number(v.monthly_allowances),email:v.email||null,temporary_password:v.email?v.temporary_password:null});onDone()}catch(e:any){onError(e.response?.data?.detail||'Could not create employee')}}
 return <form className="inline-form" onSubmit={submit}><label>Employee ID<input value={v.employee_code} onChange={e=>change('employee_code',e.target.value)} required/></label><label>Full name<input value={v.full_name} onChange={e=>change('full_name',e.target.value)} required/></label><label>Phone<input value={v.phone} onChange={e=>change('phone',e.target.value)}/></label><label>Designation<select value={v.designation} onChange={e=>change('designation',e.target.value)}>{['Cafe Manager','Assistant Manager','Head Chef','Kitchen Staff','Barista','Cashier','Waiter / Service Staff','Cleaning / Maintenance','Delivery Staff'].map(x=><option>{x}</option>)}</select></label><label>Joining date<input type="date" value={v.joining_date} onChange={e=>change('joining_date',e.target.value)}/></label><label>Monthly basic (₹)<input type="number" min="0" step="0.01" value={v.monthly_basic} onChange={e=>change('monthly_basic',e.target.value)}/></label><label>Monthly allowances (₹)<input type="number" min="0" step="0.01" value={v.monthly_allowances} onChange={e=>change('monthly_allowances',e.target.value)}/></label><label>Login email (optional)<input type="email" value={v.email} onChange={e=>change('email',e.target.value)}/></label>{v.email && <label>Temporary password<input type="password" value={v.temporary_password} onChange={e=>change('temporary_password',e.target.value)} required/></label>}<div className="form-actions"><button className="primary">Save employee</button><button type="button" className="secondary" onClick={onDone}>Cancel</button></div></form>
}
function Attendance({onError}:{onError:(s:string)=>void}) {
 const [rows,setRows]=useState<any[]>([]); const [date,setDate]=useState(new Date().toISOString().slice(0,10))
 async function load(){try{setRows((await api.get('/attendance',{params:{day:date}})).data)}catch(e:any){onError(e.response?.data?.detail||'Could not load attendance')}}
 useEffect(()=>{load()},[date])
 return <section className="panel"><div className="panel-head"><div><span className="eyebrow">DAILY TIME RECORDS</span><h3>Attendance</h3></div><input type="date" value={date} onChange={e=>setDate(e.target.value)}/></div><div className="table-wrap"><table><thead><tr><th>EMPLOYEE</th><th>CHECK IN</th><th>CHECK OUT</th><th>HOURS</th><th>STATUS</th></tr></thead><tbody>{rows.map((r,i)=><tr key={i}><td><b>{r.employee}</b><small>{r.employee_code}</small></td><td>{r.check_in?new Date(r.check_in+'Z').toLocaleTimeString():'—'}</td><td>{r.check_out?new Date(r.check_out+'Z').toLocaleTimeString():'—'}</td><td>{r.hours??'In progress'}</td><td><span className="pill">{r.status}</span></td></tr>)}{!rows.length&&<tr><td colSpan={5} className="empty">No attendance records for this date.</td></tr>}</tbody></table></div></section>
}
function Shifts({onError}:{onError:(s:string)=>void}) {
 const [rows,setRows]=useState<any[]>([]); const [name,setName]=useState('Morning'); const [start,setStart]=useState('08:00'); const [end,setEnd]=useState('16:00')
 async function load(){try{setRows((await api.get('/shifts')).data)}catch(e:any){onError(e.response?.data?.detail||'Could not load shifts')}}
 useEffect(()=>{load()},[])
 async function create(e:React.FormEvent){e.preventDefault();try{await api.post('/shifts',{shift_name:name,start_time:start,end_time:end});load()}catch(e:any){onError(e.response?.data?.detail||'Could not create shift')}}
 return <section className="panel"><div className="panel-head"><div><span className="eyebrow">ROSTER SETUP</span><h3>Shift templates</h3></div></div><form className="inline-form" onSubmit={create}><label>Shift name<input value={name} onChange={e=>setName(e.target.value)} required/></label><label>Start<input type="time" value={start} onChange={e=>setStart(e.target.value)}/></label><label>End<input type="time" value={end} onChange={e=>setEnd(e.target.value)}/></label><div className="form-actions"><button className="primary">Create shift</button></div></form><div className="table-wrap"><table><thead><tr><th>SHIFT</th><th>START</th><th>END</th></tr></thead><tbody>{rows.map(x=><tr key={x.id}><td>{x.shift_name}</td><td>{x.start_time}</td><td>{x.end_time}</td></tr>)}{!rows.length&&<tr><td colSpan={3} className="empty">No shift templates yet.</td></tr>}</tbody></table></div></section>
}
function Leave({onError}:{onError:(s:string)=>void}) {
 const [rows,setRows]=useState<any[]>([])
 async function load(){try{setRows((await api.get('/leaves')).data)}catch(e:any){onError(e.response?.data?.detail||'Could not load leave requests')}}
 useEffect(()=>{load()},[])
 async function decide(id:number,decision:string){try{await api.post(`/leaves/${id}/decision`,null,{params:{decision}});load()}catch(e:any){onError(e.response?.data?.detail||'Could not update request')}}
 return <section className="panel"><div className="panel-head"><div><span className="eyebrow">TIME OFF</span><h3>Leave requests</h3></div></div><div className="table-wrap"><table><thead><tr><th>EMPLOYEE ID</th><th>FROM</th><th>TO</th><th>REASON</th><th>STATUS / ACTION</th></tr></thead><tbody>{rows.map(x=><tr key={x.id}><td>{x.employee_id}</td><td>{x.start_date}</td><td>{x.end_date}</td><td>{x.reason||'—'}</td><td>{x.status==='PENDING'?<><button className="tiny" onClick={()=>decide(x.id,'APPROVED')}>Approve</button> <button className="tiny danger" onClick={()=>decide(x.id,'REJECTED')}>Reject</button></>:<span className="pill">{x.status}</span>}</td></tr>)}{!rows.length&&<tr><td colSpan={5} className="empty">No leave requests yet.</td></tr>}</tbody></table></div></section>
}
function Payroll({onError}:{onError:(s:string)=>void}) {
 const [month,setMonth]=useState(String(new Date().getMonth()+1)); const [year,setYear]=useState(String(new Date().getFullYear())); const [runs,setRuns]=useState<any[]>([]); const [msg,setMsg]=useState('')
 async function load(){try{setRuns((await api.get('/payroll')).data)}catch(e:any){onError(e.response?.data?.detail||'Could not load payroll')}}
 useEffect(()=>{load()},[])
 async function generate(){setMsg('');try{const r=await api.post('/payroll/generate',{month:Number(month),year:Number(year)});setMsg(`Draft payroll created for ${r.data.employees} employees. Run #${r.data.payroll_run_id}`);load()}catch(e:any){onError(e.response?.data?.detail||'Could not generate payroll')}}
 async function finalize(id:number){try{await api.post(`/payroll/${id}/finalize`);load()}catch(e:any){onError(e.response?.data?.detail||'Could not finalize payroll')}}
 return <section className="panel"><div className="panel-head"><div><span className="eyebrow">MONTH-END</span><h3>Payroll processing</h3><p className="muted">Generate a draft, review it, then finalize.</p></div></div><div className="inline-form"><label>Month<select value={month} onChange={e=>setMonth(e.target.value)}>{Array.from({length:12},(_,i)=><option value={i+1}>{new Date(2000,i,1).toLocaleString('en',{month:'long'})}</option>)}</select></label><label>Year<input type="number" value={year} onChange={e=>setYear(e.target.value)}/></label><div className="form-actions"><button className="primary" onClick={generate}>Generate draft</button></div></div>{msg&&<div className="success-msg">{msg}</div>}<div className="table-wrap"><table><thead><tr><th>PERIOD</th><th>RUN ID</th><th>STATUS</th><th>ACTION</th></tr></thead><tbody>{runs.map(r=><tr key={r.id}><td>{r.month}/{r.year}</td><td>#{r.id}</td><td><span className="pill">{r.status}</span></td><td>{r.status==='DRAFT'?<button className="tiny" onClick={()=>finalize(r.id)}>Finalize</button>:'Locked'}</td></tr>)}{!runs.length&&<tr><td colSpan={4} className="empty">No payroll runs yet.</td></tr>}</tbody></table></div><p className="muted note">This MVP payroll draft uses saved basic salary and allowances. Add overtime, incentives and deductions after reviewing employee records. Validate statutory payroll calculations before actual disbursement.</p></section>
}
