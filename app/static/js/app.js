const state={token:localStorage.getItem('wf_token'),page:'dashboard',employeesPage:1,employeeStatus:'',charts:{}};
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];

async function api(path,options={}){
  const headers={'Content-Type':'application/json',...(options.headers||{})};
  if(state.token) headers.Authorization=`Bearer ${state.token}`;
  const response=await fetch(path,{...options,headers});
  const body=await response.json().catch(()=>({success:false,message:'Server response error.',data:null,errors:['Response error']}));
  if(!response.ok && response.status===401){localStorage.removeItem('wf_token');location.reload()}
  if(!body.success) throw new Error(body.message||'Request failed');
  return body.data;
}
function toast(message,error=false){const el=$('#toast');el.textContent=message;el.className=`toast-message ${error?'error':''}`;setTimeout(()=>el.classList.add('d-none'),3000)}
function money(v){return new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0}).format(v||0)}

$('#loginForm').addEventListener('submit',async e=>{
  e.preventDefault();
  try{
    const data=await api('/api/auth/login',{method:'POST',body:JSON.stringify({username:$('#username').value,password:$('#password').value})});
    state.token=data.access_token;localStorage.setItem('wf_token',state.token);$('#displayName').textContent=data.display_name;showApp();
  }catch(err){toast(err.message,true)}
});
$('#logoutBtn').onclick=()=>{localStorage.removeItem('wf_token');location.reload()};
$('#collapseSidebar').onclick=()=>{$('#sidebar').classList.toggle('collapsed')};
$('#themeToggle').onclick=()=>document.body.classList.toggle('dark');
$('#refreshBtn').onclick=()=>loadPage(state.page);
$('#exportDashboard').onclick=()=>exportEmployees('csv');
$('#globalSearch').oninput=e=>{
  if(state.page==='employees') loadEmployees(e.target.value);
};

function showApp(){if(!state.token)return;$('#loginPage').classList.add('d-none');$('#appShell').classList.remove('d-none');loadPage('dashboard')}
if(state.token)showApp();

$$('.nav-item').forEach(btn=>btn.onclick=()=>loadPage(btn.dataset.page));

async function loadPage(page){
  state.page=page;$$('.nav-item').forEach(b=>b.classList.toggle('active',b.dataset.page===page));
  const headers={dashboard:['Executive Dashboard','Executive workforce analytics'],employees:['Employee Management','Manage the employee lifecycle'],payroll:['Payroll Management','Monthly payroll workflow'],performance:['Performance & Increments','Ratings and compensation reviews'],reports:['Reports & Exports','Operational and executive reports'],integrations:['API Integrations','External service monitoring'],audit:['Audit Logs','System activity trail']};
  $('#pageHeader').querySelector('h1').textContent=headers[page][0];$('#pageHeader').querySelector('nav').innerHTML=`Home / <strong>${headers[page][0]}</strong>`;
  if(page==='dashboard')await loadDashboard();
  if(page==='employees')await loadEmployees();
  if(page==='payroll')await loadPayroll();
  if(page==='performance')await loadPerformance();
  if(page==='reports')await loadReports();
  if(page==='integrations')await loadIntegrations();
  if(page==='audit')await loadAudit();
}

async function loadDashboard(){
  const [summary,analytics]=await Promise.all([api('/api/dashboard/summary'),api('/api/dashboard/analytics')]);
  $('#pageContent').innerHTML=`
    <div class="kpi-grid">
      ${kpi('Total employees',summary.total_employees,'All workforce')}
      ${kpi('Active employees',summary.active_employees,'Currently active')}
      ${kpi('Departments',summary.departments,'Organization units')}
      ${kpi('Monthly payroll',money(summary.monthly_payroll),'Net payroll')}
      ${kpi('Annual CTC',money(summary.annual_ctc),'All active salaries')}
      ${kpi('Average salary',money(summary.average_salary),'Per employee')}
      ${kpi('Pending approvals',summary.pending_approvals,'Payroll records')}
      ${kpi('New employees',summary.new_employees,'Last 30 days')}
      ${kpi('Avg. performance',summary.average_performance,'Out of 5')}
      ${kpi('Inactive employees',summary.inactive_employees,'Needs review')}
    </div>
    <div class="chart-grid">
      ${chartCard('Department distribution','departmentChart','wide')}
      ${chartCard('Salary grade distribution','gradeChart','')}
      ${chartCard('Monthly payroll trend','payrollChart','wide')}
      ${chartCard('Active vs inactive','statusChart','')}
      ${chartCard('Department salary expenditure','deptSalaryChart','')}
      ${chartCard('Joining trend','joiningChart','wide')}
    </div>`;
  drawChart('departmentChart','bar',analytics.department_distribution,'#2563eb');
  drawChart('gradeChart','doughnut',analytics.salary_grades,['#2563eb','#38bdf8','#14b8a6','#f59e0b','#ef4444','#94a3b8']);
  drawChart('payrollChart','line',analytics.monthly_payroll,'#7c3aed');
  drawChart('statusChart','pie',analytics.active_status,['#22c55e','#ef4444']);
  drawChart('deptSalaryChart','bar',analytics.department_salary,'#0ea5e9');
  drawChart('joiningChart','line',analytics.joining_trend,'#f97316');
}
function kpi(label,value,note){return `<div class="kpi-card"><span>${label}</span><strong>${value}</strong><small>${note}</small></div>`}
function chartCard(title,id,w){return `<div class="chart-card ${w}"><h3>${title}</h3><div class="chart-wrap"><canvas id="${id}"></canvas></div></div>`}
function drawChart(id,type,data,colors){
  if(state.charts[id])state.charts[id].destroy();
  state.charts[id]=new Chart(document.getElementById(id),{type,data:{labels:data.map(x=>x.name),datasets:[{label:'Value',data:data.map(x=>x.value),backgroundColor:colors,borderColor:colors,borderWidth:type==='line'?2:1,tension:.35,fill:false}]},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:type==='pie'||type==='doughnut',position:'bottom'}},scales:type==='pie'||type==='doughnut'?{}:{y:{beginAtZero:true}}}});
}

async function loadMeta(){
  const data=await api('/api/departments');
  $('#departmentSelect').innerHTML=data.departments.map(d=>`<option value="${d.Department_Id}">${d.Department_Name}</option>`).join('');
  $('#designationSelect').innerHTML=data.designations.map(d=>`<option value="${d.Designation_Id}">${d.Designation_Name}</option>`).join('');
}
async function loadEmployees(search='',status=state.employeeStatus){
  state.employeeStatus=status;
  const data=await api(`/api/employees?search=${encodeURIComponent(search)}&status=${encodeURIComponent(status)}&page=${state.employeesPage}&page_size=20`);
  $('#pageContent').innerHTML=`<div class="panel"><div class="toolbar"><input id="employeeSearch" class="form-control search-box" placeholder="Search employees..." value="${search.replace(/"/g,'&quot;')}"><div class="toolbar-actions"><select id="statusFilter" class="form-control"><option value="">All status</option><option>Active</option><option>Inactive</option></select><button class="btn btn-outline-secondary" id="csvExport">CSV</button><button class="btn btn-outline-secondary" id="jsonExport">JSON</button><button class="btn btn-primary" id="addEmployee">+ Add employee</button></div></div><div class="table-wrap"><table class="data-table"><thead><tr><th>Code</th><th>Name</th><th>Department</th><th>Designation</th><th>Type</th><th>Joining</th><th>Monthly gross</th><th>Annual CTC</th><th>Grade</th><th>Status</th><th>Actions</th></tr></thead><tbody>${data.items.map(row=>`<tr><td>${row.Employee_Code}</td><td><strong>${row.First_Name} ${row.Last_Name}</strong><br><small>${row.Email}</small></td><td>${row.Department_Name}</td><td>${row.Designation_Name}</td><td>${row.Employment_Type}</td><td>${row.Joining_Date}</td><td>${money(row.Gross_Salary)}</td><td>${money(row.Annual_CTC)}</td><td>${row.Salary_Grade}</td><td><span class="status ${row.Employee_Status==='Active'?'':'inactive'}">${row.Employee_Status}</span></td><td class="table-actions"><button data-edit="${row.Employee_Id}" title="Edit">✎</button><button data-delete="${row.Employee_Id}" title="Delete">⌫</button></td></tr>`).join('')||'<tr><td colspan="11">No employees found.</td></tr>'}</tbody></table></div><div class="pagination"><span>${data.total} records</span><button class="btn btn-sm btn-outline-secondary" id="prevEmployees" ${data.page<=1?'disabled':''}>Previous</button><button class="btn btn-sm btn-outline-secondary" id="nextEmployees" ${data.page>=data.pages?'disabled':''}>Next</button></div></div>`;
  $('#employeeSearch').oninput=e=>loadEmployees(e.target.value);
  $('#statusFilter').onchange=e=>{state.employeesPage=1;loadEmployees('',e.target.value)};
  $('#addEmployee').onclick=()=>openEmployeeModal();
  $('#csvExport').onclick=()=>exportEmployees('csv');
  $('#jsonExport').onclick=()=>exportEmployees('json');
  $('#prevEmployees').onclick=()=>{state.employeesPage--;loadEmployees()};
  $('#nextEmployees').onclick=()=>{state.employeesPage++;loadEmployees()};
  $$('[data-edit]').forEach(b=>b.onclick=()=>openEmployeeModal(+b.dataset.edit));
  $$('[data-delete]').forEach(b=>b.onclick=()=>deleteEmployee(+b.dataset.delete));
}

async function openEmployeeModal(id=null){
  await loadMeta();$('#employeeForm').reset();$('#employeeId').value=id||'';$('#employeeModalTitle').textContent=id?'Edit employee':'Add employee';
  if(id){
    const row=await api(`/api/employees/${id}`);
    Object.keys(row).forEach(key=>{
      const el=$('#employeeForm').elements[key];
      if(el)el.value=row[key]??el.value;
    });
    const salaryMap={
      basic_salary:'Basic_Salary',hra:'HRA',allowances:'Allowances',
      incentives:'Incentives',deductions:'Deductions',
      department_id:'Department_Id',designation_id:'Designation_Id',
      employee_code:'Employee_Code',first_name:'First_Name',last_name:'Last_Name',
      email:'Email',mobile_number:'Mobile_Number',date_of_birth:'Date_Of_Birth',
      address:'Address',employment_type:'Employment_Type',joining_date:'Joining_Date',
      work_location:'Work_Location',employee_status:'Employee_Status',
      skills:'Skills',total_experience:'Total_Experience',remarks:'Remarks'
    };
    Object.entries(salaryMap).forEach(([field,key])=>{
      const el=$('#employeeForm').elements[field];
      if(el&&row[key]!=null)el.value=row[key];
    });
    $('#employeeForm').elements.department_id.value=row.Department_Id;
    $('#employeeForm').elements.designation_id.value=row.Designation_Id;
  }
  $('#modalBackdrop').classList.remove('d-none');updateSalaryPreview();
}
function closeModal(){if($('#employeeForm').dataset.dirty==='true'&&!confirm('Discard unsaved changes?'))return;$('#employeeForm').dataset.dirty='false';$('#modalBackdrop').classList.add('d-none')}
$('#closeEmployeeModal').onclick=closeModal;$('#cancelEmployee').onclick=closeModal;
$('#employeeForm').oninput=()=>{$('#employeeForm').dataset.dirty='true';updateSalaryPreview()};

function updateSalaryPreview(){
  const f=$('#employeeForm').elements,basic=+f.basic_salary.value||0,hra=+f.hra.value||0,allow=+f.allowances.value||0,inc=+f.incentives.value||0,ded=+f.deductions.value||0;
  const gross=basic+hra+allow+inc,net=gross-ded,grade=gross>=150000?'A+':gross>=100000?'A':gross>=75000?'B':gross>=45000?'C':gross>=25000?'D':'E';
  $('#previewGross').textContent=money(gross);$('#previewNet').textContent=money(net);$('#previewCtc').textContent=money(gross*12*1.12);$('#previewGrade').textContent=grade;
}
$('#employeeForm').onsubmit=async e=>{
  e.preventDefault();
  const form=new FormData(e.target),payload=Object.fromEntries(form.entries());
  ['department_id','designation_id','basic_salary','hra','allowances','incentives','deductions','total_experience'].forEach(k=>payload[k]=+payload[k]);
  const id=$('#employeeId').value;
  try{await api(id?`/api/employees/${id}`:'/api/employees',{method:id?'PUT':'POST',body:JSON.stringify(payload)});toast(id?'Employee updated.':'Employee saved.');closeModal();$('#employeeForm').dataset.dirty='false';state.employeesPage=1;loadEmployees()}catch(err){toast(err.message,true)}
};
async function deleteEmployee(id){if(!confirm('Soft delete this employee?'))return;try{await api(`/api/employees/${id}`,{method:'DELETE'});toast('Employee deleted.');loadEmployees()}catch(err){toast(err.message,true)}}

async function exportEmployees(format){
  const res=await fetch(`/api/export/employees?format=${format}`,{headers:{Authorization:`Bearer ${state.token}`}});
  const blob=await res.blob(),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=`employees.${format==='json'?'json':'csv'}`;a.click();URL.revokeObjectURL(url);
}

async function loadPayroll(){
  const data=await api('/api/payroll');
  $('#pageContent').innerHTML=`<div class="panel"><div class="toolbar"><div><strong>Monthly payroll</strong><div style="color:var(--muted);font-size:12px">${data.total} records</div></div><div class="toolbar-actions"><input id="payrollMonth" type="month" class="form-control"><button id="calculatePayroll" class="btn btn-primary">Generate payroll</button></div></div><div class="table-wrap"><table class="data-table"><thead><tr><th>Employee</th><th>Department</th><th>Salary month</th><th>Gross</th><th>Net</th><th>Status</th><th>Action</th></tr></thead><tbody>${data.items.slice(0,100).map(r=>`<tr><td>${r.First_Name} ${r.Last_Name}<br><small>${r.Employee_Code}</small></td><td>${r.Department_Name}</td><td>${r.Salary_Month}</td><td>${money(r.Gross_Salary)}</td><td>${money(r.Net_Salary)}</td><td><span class="status">${r.Status}</span></td><td><button class="btn btn-sm btn-outline-secondary" data-process="${r.Payroll_Id}">Update status</button></td></tr>`).join('')}</tbody></table></div></div>`;
  $('#calculatePayroll').onclick=async()=>{
    const month=$('#payrollMonth').value;if(!month)return toast('Select a salary month.',true);
    try{await api('/api/payroll/calculate',{method:'POST',body:JSON.stringify({salary_month:month+'-01'})});toast('Payroll calculated.');loadPayroll()}catch(err){toast(err.message,true)}
  };
  $$('[data-process]').forEach(b=>b.onclick=async()=>{
    const status=prompt('Enter status: Under Review, Approved, or Processed','Approved');if(!status)return;
    try{await api('/api/payroll/process',{method:'POST',body:JSON.stringify({payroll_id:+b.dataset.process,status})});toast('Payroll status updated.');loadPayroll()}catch(err){toast(err.message,true)}
  });
}
async function loadPerformance(){
  $('#pageContent').innerHTML=`<div class="panel" style="padding:24px"><h3>Performance & increment management</h3><p>Sample performance and increment records are available in the database. Use the reports module for consolidated views.</p><button class="btn btn-primary" onclick="loadPage('reports')">Open increment reports</button></div>`;
}
async function loadReports(){
  $('#pageContent').innerHTML=`<div class="kpi-grid"><div class="kpi-card"><span>Employee report</span><strong>CSV / JSON</strong><button class="btn btn-sm btn-primary mt-2" onclick="exportEmployees('csv')">Download CSV</button></div><div class="kpi-card"><span>Payroll report</span><strong>200+ records</strong><button class="btn btn-sm btn-primary mt-2" onclick="loadPage('payroll')">View payroll</button></div><div class="kpi-card"><span>Increment report</span><strong>Approval history</strong><button class="btn btn-sm btn-primary mt-2" onclick="loadPage('performance')">Open module</button></div></div>`;
}
async function loadIntegrations(){$('#pageContent').innerHTML=`<div class="panel" style="padding:24px"><h3>External API integration</h3><p>Configure the configurable REST integration client in <code>app/integrations</code>. Mock and public API modes are supported for local demonstrations.</p><button class="btn btn-primary" onclick="window.open('https://jsonplaceholder.typicode.com/users','_blank')">Test public API</button></div>`}
async function loadAudit(){
  const rows=await api('/api/audit-logs');
  $('#pageContent').innerHTML=`<div class="panel"><div class="table-wrap"><table class="data-table"><thead><tr><th>Time</th><th>Entity</th><th>Action</th><th>User</th><th>Details</th></tr></thead><tbody>${rows.map(r=>`<tr><td>${r.Created_On}</td><td>${r.Entity_Name}</td><td>${r.Action}</td><td>${r.User_Name||'-'}</td><td>${r.Details||''}</td></tr>`).join('')}</tbody></table></div></div>`;
}
