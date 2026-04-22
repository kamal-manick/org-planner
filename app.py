import streamlit as st
import pandas as pd
import json
from io import StringIO

st.set_page_config(page_title="Org Planner", page_icon="🌿", layout="wide", initial_sidebar_state="expanded", menu_items=None)


with st.sidebar:
    st.title('🌿 Org Planner')
    st.caption('Discover an exciting self-serve tool designed to empower management in optimizing organizational structure! \
               With this interactive org chart, you can easily drag and drop to move resources across the organization. \
               Instantly see updates to span of control and headcounts as you make changes—making planning both dynamic and engaging!')
    uploaded = st.file_uploader("📁 Upload your org chart (CSV)", type=["csv"])

if uploaded:

    raw_data = uploaded.read()
    decoded_data = raw_data.decode("cp1252", errors="backslashreplace")
    file_like = StringIO(decoded_data)

    df = pd.read_csv(file_like)
    df["manager"] = df["manager"].fillna("None")
    employees = df[["user_name", "name", "manager"]].to_dict(orient="records")
    

    org_json = json.dumps({"employees": employees})

    html = f"""
    <style>
    body {{ font-family: sans-serif; }}
    #controls {{ margin: 16px; display: flex; align-items: center; gap: 30px; flex-wrap: wrap; }}
    #filter-input {{ padding: 8px 12px; border: 1px solid #bbb; border-radius: 4px; font-size: 14px; }}
    #legend {{ background: #fefefe; padding: 10px 14px; border: 1px solid #ccc; border-radius: 6px; font-size: 11px; }}
    #chart-container {{ display: flex; overflow-x: auto; gap: 40px; padding: 10px 10px; flex-wrap: nowrap; font-size: 11px;}}
    .container {{ display: flex; flex-direction: column; align-items: center; position: relative; }}
    .children {{ display: flex; flex-wrap: nowrap; justify-content: center; gap: 20px; padding: 5px; border: 1px dashed #ccc; border-radius: 6px; background: #ffffff;}}
    .ic-cluster {{ display: flex; flex-wrap: wrap; gap: 12px; justify-content: center; margin-top: 8px; align-content: flex-start; }}
    .card {{ border: 1px solid #bbb; border-radius: 6px; padding: 5px 10px; text-align: center; width: 100px; background: #f0f8ff;}}
    .name {{ font-weight: 600; color: #333; display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow: hidden; text-overflow: ellipsis; white-space: pre-wrap; word-break: break-word; line-height: 1.4em; max-height: 2.8em;}}
    .stats {{ font-size: 10px; color: #555; margin-top: 6px; }}
    .connector {{ height: 20px; width: 2px; background: #999;}}
    .card.drag-over {{ border-color: #0078D7; background: #e6f7ff; }}
    .span-low {{ background: #ffe6e6; border-color: #cc0000; }}
    .span-mid-0 {{ background: #e6f7e6; border-color: #66cc66; }}
    .span-mid-1 {{ background: #d2f2d2; border-color: #55bb55; }}
    .span-mid-2 {{ background: #bff0bf; border-color: #44aa44; }}
    .span-mid-3 {{ background: #a6e8a6; border-color: #339933; }}
    .span-mid-4 {{ background: #8fe28f; border-color: #228822; }}
    .span-high {{ background: #fffacc; border-color: #ccaa00; }}
    .hidden {{display:none !important;}}
    button {{appearance: none;background-color: #FFFFFF;border-width: 0;box-sizing: border-box;color: #000000;cursor: pointer;display: inline-block;font-family: Clarkson,Helvetica,sans-serif;font-size: 14px;font-weight: 500;letter-spacing: 0;line-height: 1em;margin: 0;opacity: 1;outline: 0;padding: 1.5em 2.2em;position: relative;text-align: center;text-decoration: none;text-rendering: geometricprecision;text-transform: uppercase;transition: opacity 300ms cubic-bezier(.694, 0, 0.335, 1),background-color 100ms cubic-bezier(.694, 0, 0.335, 1),color 100ms cubic-bezier(.694, 0, 0.335, 1);user-select: none;-webkit-user-select: none;touch-action: manipulation;vertical-align: baseline;white-space: nowrap;}}
    button:before {{animation: opacityFallbackOut .5s step-end forwards;backface-visibility: hidden;background-color: #EBEBEB;clip-path: polygon(-1% 0, 0 0, -25% 100%, -1% 100%);content: "";height: 100%;left: 0;position: absolute;top: 0;transform: translateZ(0);transition: clip-path .5s cubic-bezier(.165, 0.84, 0.44, 1), -webkit-clip-path .5s cubic-bezier(.165, 0.84, 0.44, 1);width: 100%;}}
    button:hover:before {{animation: opacityFallbackIn 0s step-start forwards;clip-path: polygon(0 0, 101% 0, 101% 101%, 0 101%);}}
    button:after {{background-color: #FFFFFF;}}
    button span {{z-index: 1;position: relative;}}
    </style>

    <div id="chart-container"></div>
    <div id="controls">
        <input class="hidden" type="text" id="filter-input" placeholder="🔎 Filter by name..." />
        <label class="hidden"><input type="checkbox" id="toggle-ics" checked /> Show ICs</label>
        <button id="download-btn"><span>📸 Download Org Chart</span></button>
        <button id="exportBtn"><span>⬇️ Download Org Data</span></button>
    </div>

    <script src="https://code.jquery.com/jquery-3.7.1.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/html2canvas@1.4.1/dist/html2canvas.min.js"></script>
    <script>

    const orgData = {org_json};
    let idMap = {{}};

    function convertToCSV(data) {{
        const headers = Object.keys(data[0]).join(",") + "\\n";
        const rows = data.map(row => Object.values(row).join(",")).join("\\n");
        return headers + rows;
    }}

    function downloadCSV(csvContent, fileName) {{
        const blob = new Blob([csvContent], {{ type: "text/csv" }});
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = fileName;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    }}

    function breakText(text) {{
        const [first, ...rest] = text.split(" ");
        return `${{first}}<br>${{rest.join(" ")}}`;
    }}

    function countSpan(emp) {{
        const children = orgData.employees.filter(e => e.manager === emp.name);
        let total = 0;
        let managerCount = 0;
        children.forEach(child => {{
            const [childSpan, childTotal, childMgrs] = countSpan(child);
            total += childTotal + 1;
            if (orgData.employees.some(e => e.manager === child.name)) {{
                managerCount += 1 + childMgrs;
            }}
        }});
        const denom = managerCount + 1;
        const orgSpan = denom ? total / denom : 0;
        const span = children.length
        return [span, total, managerCount, orgSpan];
    }}

    function getSpanClass(span) {{
        if (span < 6) return "span-low";
        if (span <= 14) {{
            const lvl = Math.min(Math.floor((span - 6) / 2), 4);
            return `span-mid-${{lvl}}`;
        }}
        return "span-high";
    }}

    function renderTree() {{
        const container = document.getElementById("chart-container");
        container.innerHTML = "";

        idMap = {{}};
        orgData.employees.forEach(e => {{ idMap[e.user_name] = {{ ...e, children: [] }}; }});
        orgData.employees.forEach(e => {{
            const manager = Object.values(idMap).find(x => x.name === e.manager);
            if (manager) manager.children.push(idMap[e.user_name]);
        }});

        const filterText = document.getElementById("filter-input").value.toLowerCase();
        const showICs = document.getElementById("toggle-ics").checked;
        const allNames = new Set(orgData.employees.map(e => e.name));
        const roots = Object.values(idMap).filter(e =>
            (!allNames.has(e.manager) || e.manager === "None") &&
            e.name.toLowerCase().includes(filterText)
        );

        roots.forEach(root => {{
            container.appendChild(renderNode(root, showICs));
        }});
    }}

    function renderNode(emp, showICs) {{
        const wrapper = document.createElement("div");
        wrapper.className = "container";

        const card = document.createElement("div");
        const [span, headcount] = countSpan(emp);
        card.draggable = true;
        card.id = emp.user_name;

        if (headcount == 0) {{
            card.className = `card dropzone`;
            card.innerHTML = `<div class='name'>${{breakText(emp.name)}}</div>`;
        }} else {{
            const spanClass = getSpanClass(span);
            card.className = `card dropzone ${{spanClass}}`;
            card.innerHTML = `
                <div class='name'>${{breakText(emp.name)}}</div>
                <div class='stats'>Span: ${{span}} | HC: ${{headcount}}</div>
                `;
        }}
        
        wrapper.appendChild(card);

        card.addEventListener("dragstart", e => {{
            e.dataTransfer.setData("text/plain", emp.user_name);
        }});
        card.addEventListener("dragover", e => {{
            e.preventDefault();
            card.classList.add("drag-over");
        }});
        card.addEventListener("dragleave", () => card.classList.remove("drag-over"));
        card.addEventListener("drop", e => {{
            e.preventDefault();
            card.classList.remove("drag-over");
            const draggedId = e.dataTransfer.getData("text/plain");
            if (draggedId && draggedId !== emp.user_name) {{
                const dragged = orgData.employees.find(x => x.user_name === draggedId);
                if (dragged) {{
                    dragged.manager = emp.name;
                    renderTree();
                }}
            }}
        }});

        if (emp.children.length > 0) {{
            const childrenDiv = document.createElement("div");
            childrenDiv.className = "children";

            const mgrs = emp.children.filter(c => c.children.length > 0);
            const ics = emp.children.filter(c => c.children.length === 0);

            mgrs.forEach(child => childrenDiv.appendChild(renderNode(child, showICs)));

            if (showICs && ics.length > 0) {{
                const icCluster = document.createElement("div");
                icCluster.className = "ic-cluster";
                ics.forEach(ic => {{
                    const icCard = document.createElement("div");
                    const [icSpan, icCount] = countSpan(ic);
                    icCard.draggable = true;
                    icCard.id = ic.user_name;
                    if (icCount == 0) {{
                        icCard.className = `card dropzone`;
                        icCard.innerHTML = `<div class='name'>${{breakText(ic.name)}}</div>`;
                    }} else {{
                        const icClass = getSpanClass(icSpan);
                        icCard.className = `card dropzone ${{icClass}}`;
                        icCard.innerHTML = `
                        <div class='name'>${{breakText(ic.name)}}</div>
                        <div class='stats'>Span: ${{icspan}} | HC: ${{icCount}}</div>
                        `;
                    }}
                    
                    icCard.addEventListener("dragstart", e => {{
                        e.dataTransfer.setData("text/plain", ic.user_name);
                    }});
                    icCard.addEventListener("dragover", e => {{
                        e.preventDefault();
                        icCard.classList.add("drag-over");
                    }});
                    icCard.addEventListener("dragleave", () => icCard.classList.remove("drag-over"));
                    icCard.addEventListener("drop", e => {{
                        e.preventDefault();
                        icCard.classList.remove("drag-over");
                        const draggedId = e.dataTransfer.getData("text/plain");
                        if (draggedId && draggedId !== ic.user_name) {{
                            const dragged = orgData.employees.find(x => x.user_name === draggedId);
                            if (dragged) {{
                                dragged.manager = ic.name;
                                renderTree();
                            }}
                        }}
                    }});
                    icCluster.appendChild(icCard);
                }});
                childrenDiv.appendChild(icCluster);
            }}
            wrapper.appendChild(document.createElement("div")).className = "connector";
            wrapper.appendChild(childrenDiv);
        }}
        return wrapper;
    }}

    document.getElementById("toggle-ics").addEventListener("change", renderTree);
    document.getElementById("filter-input").addEventListener("input", renderTree);
    document.getElementById("download-btn").addEventListener("click", () => {{
        const chart = document.getElementById("chart-container");
        html2canvas(chart, {{
            backgroundColor: "#ffffff",
            scale: 2,
            scrollX: 0,
            scrollY: 0,
            windowWidth: chart.scrollWidth + 20,
            windowHeight: chart.scrollHeight + 10
        }}).then(canvas => {{
            const link = document.createElement("a");
            link.download = "org_chart.png";
            link.href = canvas.toDataURL("image/png");
            link.click();
        }});
    }});

    document.getElementById("exportBtn").addEventListener("click", () => {{
      const csvData = convertToCSV(orgData.employees);
      downloadCSV(csvData, "updated_org_data.csv");
    }});

    window.addEventListener("DOMContentLoaded", () => {{
        renderTree();
    }});
    </script>
    """

    st.components.v1.html(html, height=2160, scrolling=True)