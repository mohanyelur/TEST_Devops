import { useEffect,useState } from "react";
const API=import.meta.env.VITE_API_BASE_URL||"/api";
const blank={name:"",email:"",department:"",role:""};
export default function App(){
 const [rows,setRows]=useState([]),[form,setForm]=useState(blank),[editing,setEditing]=useState(null),[error,setError]=useState(""),[loading,setLoading]=useState(true);
 async function load(){setError("");try{const r=await fetch(API+"/employees");if(!r.ok)throw Error("Unable to load employees");setRows(await r.json())}catch(e){setError(e.message)}finally{setLoading(false)}}
 useEffect(()=>{load()},[]);
 function change(e){setForm({...form,[e.target.name]:e.target.value})}
 async function save(e){e.preventDefault();setError("");try{const r=await fetch(API+"/employees"+(editing?"/"+editing:""),{method:editing?"PUT":"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(form)});const d=r.status===204?null:await r.json();if(!r.ok)throw Error(d?.error||"Request failed");setForm(blank);setEditing(null);await load()}catch(e){setError(e.message)}}
 function edit(row){setEditing(row.id);setForm({name:row.name,email:row.email,department:row.department,role:row.role})}
 async function remove(id){if(!window.confirm("Delete this employee?"))return;try{const r=await fetch(API+"/employees/"+id,{method:"DELETE"});if(!r.ok)throw Error("Delete failed");await load()}catch(e){setError(e.message)}}
 return <main className="shell"><header><div><p className="eyebrow">PEOPLE OPERATIONS</p><h1>Employee Management</h1><p className="sub">Manage your team in one place.</p></div><div className="count"><strong>{rows.length}</strong><span>Employees</span></div></header>
 {error&&<div className="alert">{error}</div>}
 <section className="panel"><h2>{editing?"Update employee":"Add employee"}</h2><form onSubmit={save} className="form">{["name","email","department","role"].map(k=><label key={k}>{k}<input name={k} value={form[k]} onChange={change} required type={k==="email"?"email":"text"} placeholder={"Enter "+k}/></label>)}<div className="actions"><button>{editing?"Save changes":"Add employee"}</button>{editing&&<button type="button" className="secondary" onClick={()=>{setEditing(null);setForm(blank)}}>Cancel</button>}</div></form></section>
 <section className="panel"><div className="section-head"><h2>Team directory</h2><button className="secondary" onClick={load}>Refresh</button></div>{loading?<p>Loading…</p>:rows.length===0?<p className="empty">No employees yet. Add your first team member above.</p>:<div className="table-wrap"><table><thead><tr><th>Name</th><th>Email</th><th>Department</th><th>Role</th><th>Actions</th></tr></thead><tbody>{rows.map(r=><tr key={r.id}><td>{r.name}</td><td>{r.email}</td><td>{r.department}</td><td>{r.role}</td><td><button className="small secondary" onClick={()=>edit(r)}>Edit</button> <button className="small danger" onClick={()=>remove(r.id)}>Delete</button></td></tr>)}</tbody></table></div>}</section><footer>React · Flask · PostgreSQL</footer></main>
}
