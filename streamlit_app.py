import streamlit as st
import requests, time

st.set_page_config(page_title="PROJECT ORBIT",page_icon="🌐",layout="wide")
st.markdown("""<style>.stApp{background:#0e1117;color:#f1f5f9}[data-testid="stSidebar"]{background:#111827}</style>""",unsafe_allow_html=True)

DEFAULT_BACKEND="https://velvet-colleagues-meanwhile-usgs.trycloudflare.com"
if "orbit_api" not in st.session_state: st.session_state.orbit_api=DEFAULT_BACKEND
st.sidebar.title("🌐 PROJECT ORBIT")
st.sidebar.caption("Distribution control center")
page=st.sidebar.radio("Navigation",["Overview","Campaign Manager","Publisher Network","Routes","Analytics","About"])
st.sidebar.divider()
st.sidebar.subheader("Connection")
st.session_state.orbit_api=st.sidebar.text_input("Backend URL",st.session_state.orbit_api).strip().rstrip("/")
token=st.sidebar.text_input("Admin API token",type="password",help="Token from the ORBIT VPS .orbit_admin_token file.")
api=st.session_state.orbit_api
headers={"X-ORBIT-ADMIN":token}

def call(method,path,payload=None):
    if not api or not token:return None,"Enter backend URL and admin token."
    try:
        r=requests.request(method,api+path,headers=headers,json=payload,timeout=25)
        try:d=r.json()
        except Exception:d={"error":r.text[:500]}
        if r.ok:return d,None
        return None,d.get("error",f"HTTP {r.status_code}")
    except Exception as e:return None,str(e)

def campaigns():
    d,e=call("GET","/v1/admin/campaigns")
    return (d.get("campaigns",[]),e) if d else ([],e)
def placements():
    d,e=call("GET","/v1/admin/placements")
    return (d.get("placements",[]),e) if d else ([],e)
def routes():
    d,e=call("GET","/v1/admin/routes")
    return (d.get("routes",[]),e) if d else ([],e)
def refresh(): st.rerun()

try:
    hr=requests.get(api+"/health",timeout=8)
    health=hr.json() if hr.ok else None
except Exception:health=None
st.title("🌐 PROJECT ORBIT")
st.caption("Campaign distribution and publisher infrastructure")
if health:st.success("Core status: "+str(health.get("status","operational")).upper())
else:st.warning("Backend health unavailable. Confirm tunnel URL.")
st.sidebar.caption("Admin actions require your token. Token is used for requests in this session.")

if page=="Overview":
    st.subheader("Platform Overview")
    cs,ce=campaigns(); ps,pe=placements(); rs,re=routes()
    a,b,c,d=st.columns(4)
    a.metric("Campaigns",len(cs));b.metric("Published",sum(1 for x in cs if x.get("status")=="published"))
    c.metric("Placements",len(ps));d.metric("Routes",len(rs))
    if ce:st.error(ce)
    if pe:st.caption("Placements: "+str(pe))
    if re:st.caption("Routes: "+str(re))
    st.subheader("Campaigns")
    for x in cs[:10]:
        st.markdown(f"**{x.get('title','Campaign')}** · {x.get('status','')} · Impressions {x.get('impressions',0)} · Clicks {x.get('clicks',0)}")
    if st.button("Refresh overview"):refresh()

elif page=="Campaign Manager":
    st.subheader("Create campaign")
    with st.form("campaign_create",clear_on_submit=True):
        slug=st.text_input("Unique slug").strip().lower()
        advertiser=st.text_input("Advertiser / brand")
        title=st.text_input("Title")
        body=st.text_area("Promotional copy")
        image_url=st.text_input("Image URL (optional)")
        action=st.selectbox("CTA action",["open_bot","join_group","visit_website","order_now","subscribe","download_app","contact_us","learn_more","register","book_now"])
        label=st.text_input("CTA label","Learn More")
        destination=st.text_input("Destination URL","https://")
        start=st.text_input("Start timestamp (Unix; optional)")
        end=st.text_input("End timestamp (Unix; optional)")
        create=st.form_submit_button("Create draft",use_container_width=True)
    if create:
        try:
            payload={"slug":slug,"advertiser":advertiser,"title":title,"body":body,"image_url":image_url,"cta_action":action,"cta_label":label,"destination_url":destination,"starts_at":int(start) if start.strip() else None,"ends_at":int(end) if end.strip() else None}
            d,e=call("POST","/v1/admin/campaigns",payload)
            if d:st.success(f"Created draft {d.get('slug')} · ID {d.get('campaign_id')}")
            else:st.error(e)
        except ValueError:st.error("Timestamps must be numeric Unix timestamps or blank.")
    st.divider();st.subheader("Edit and manage")
    cs,e=campaigns()
    if e:st.error(e)
    if cs:
        choices={f"{x.get('title','Untitled')} · {x.get('status')} · {x.get('id')}":x for x in cs}
        selected=st.selectbox("Select campaign",list(choices))
        x=choices[selected];cid=x["id"]
        with st.form("campaign_edit"):
            eslug=st.text_input("Slug",x.get("slug",""))
            advertiser2=st.text_input("Advertiser",x.get("advertiser",""))
            etitle=st.text_input("Title",x.get("title",""))
            ebody=st.text_area("Copy",x.get("body",""))
            eimage=st.text_input("Image URL",x.get("image_url") or "")
            eaction=st.selectbox("CTA",["open_bot","join_group","visit_website","order_now","subscribe","download_app","contact_us","learn_more","register","book_now"],index=["open_bot","join_group","visit_website","order_now","subscribe","download_app","contact_us","learn_more","register","book_now"].index(x.get("cta_action","learn_more")) if x.get("cta_action") in ["open_bot","join_group","visit_website","order_now","subscribe","download_app","contact_us","learn_more","register","book_now"] else 7)
            elabel=st.text_input("CTA label",x.get("cta_label","Learn More"))
            edest=st.text_input("Destination",x.get("destination_url",""))
            estart=st.text_input("Start Unix timestamp (blank = none)",str(x.get("starts_at") or ""))
            eend=st.text_input("End Unix timestamp (blank = none)",str(x.get("ends_at") or ""))
            save=st.form_submit_button("Save changes")
        if save:
            try:
                payload={"slug":eslug,"advertiser":advertiser2,"title":etitle,"body":ebody,"image_url":eimage,"cta_action":eaction,"cta_label":elabel,"destination_url":edest,"starts_at":int(estart) if estart.strip() else None,"ends_at":int(eend) if eend.strip() else None}
                d,e=call("POST",f"/v1/admin/campaigns/{cid}/update",payload)
                if d:st.success("Campaign updated.")
                else:st.error(e)
            except ValueError:st.error("Timestamps must be numeric or blank.")
        st.write("Status:",x.get("status"))
        st.write("Impressions:",x.get("impressions",0)," · Clicks:",x.get("clicks",0))
        st.code(api+"/c/"+x.get("slug",""))
        if x.get("status")=="published":
            if st.button("Pause selected campaign"):
                d,e=call("POST",f"/v1/admin/campaigns/{cid}/pause")
                if d:st.success("Paused");refresh()
                else:st.error(e)
        else:
            if st.button("Publish selected campaign"):
                d,e=call("POST",f"/v1/admin/campaigns/{cid}/publish")
                if d:st.success("Published");refresh()
                else:st.error(e)
        st.link_button("Preview campaign",api+"/c/"+x.get("slug",""))
    else:st.info("No campaigns returned.")
    if st.button("Refresh campaigns"):refresh()

elif page=="Publisher Network":
    st.subheader("Placements")
    ps,e=placements();cs,ce=campaigns()
    if e:st.error(e)
    if ce:st.caption(ce)
    if ps:
        for p in ps:
            pid=p.get("id")
            with st.expander(f"{p.get('name',pid)} · {p.get('status','')}"):
                st.json(p)
                if cs and pid:
                    opts=["-- choose --"]+[f"{c.get('title')} | {c.get('id')}" for c in cs]
                    choice=st.selectbox("Campaign assignment",opts,key="campaign_"+str(pid))
                    active=st.checkbox("Assignment enabled",True,key="enabled_"+str(pid))
                    if st.button("Apply assignment",key="apply_"+str(pid)):
                        if choice=="-- choose --":st.warning("Select a campaign first.")
                        else:
                            cid=choice.split("|")[-1].strip()
                            d,e=call("POST",f"/v1/admin/placements/{pid}/campaigns",{"campaign_id":cid,"active":active})
                            if d:st.success("Assignment updated")
                            else:st.error(e)
                status=p.get("status")
                if status=="pending":
                    st.caption("Pending ownership verification.")
                    if st.button("Verify",key="verify_"+str(pid)):
                        d,e=call("POST",f"/v1/admin/placements/{pid}/verify")
                        if d:st.success("Verification endpoint response received");st.json(d)
                        else:st.error(e)
                if status=="verified" and st.button("Activate",key="activate_"+str(pid)):
                    d,e=call("POST",f"/v1/admin/placements/{pid}/activate")
                    if d:st.success("Activated");refresh()
                    else:st.error(e)
                if status=="active" and st.button("Pause placement",key="pause_"+str(pid)):
                    d,e=call("POST",f"/v1/admin/placements/{pid}/pause")
                    if d:st.success("Paused");refresh()
                    else:st.error(e)
    else:st.info("No placements returned.")
    st.divider();st.subheader("Create placement")
    with st.form("placement_create"):
        pname=st.text_input("Placement name")
        channel=st.text_input("Channel / type", "website")
        routeid=st.text_input("Route ID")
        origin=st.text_input("Publisher origin (HTTPS website origin)")
        psubmit=st.form_submit_button("Create placement")
    if psubmit:
        payload={"name":pname,"channel":channel,"route_id":routeid,"origin":origin}
        d,e=call("POST","/v1/admin/placements",payload)
        if d:st.success("Placement created");st.json(d)
        else:st.error("Creation request failed: "+str(e))
    if st.button("Refresh placements"):refresh()

elif page=="Routes":
    st.subheader("Distribution Routes")
    rs,e=routes()
    if e:st.error(e)
    for r in rs:
        rid=r.get("id")
        with st.expander(f"{r.get('name',r.get('slug',rid))} · {r.get('status','')}"):
            st.json(r)
            if rid and r.get("status") not in ("active","activated"):
                if st.button("Activate route",key="routeact_"+str(rid)):
                    d,e=call("POST",f"/v1/admin/routes/{rid}/activate")
                    if d:st.success("Route activated");refresh()
                    else:st.error(e)
            if rid and r.get("status")=="active":
                if st.button("Pause route",key="routepause_"+str(rid)):
                    d,e=call("POST",f"/v1/admin/routes/{rid}/pause")
                    if d:st.success("Route paused");refresh()
                    else:st.error(e)
    st.divider();st.subheader("Create route")
    with st.form("route_create"):
        rname=st.text_input("Route name")
        rslug=st.text_input("Route slug")
        rchannel=st.text_input("Route channel", "website")
        capsule=st.text_input("Fallback capsule slug (optional)")
        rsubmit=st.form_submit_button("Create route")
    if rsubmit:
        d,e=call("POST","/v1/admin/routes",{"name":rname,"slug":rslug,"channel":rchannel,"capsule_slug":capsule})
        if d:st.success("Route creation response");st.json(d)
        else:st.error("Creation request failed: "+str(e))
    if st.button("Refresh routes"):refresh()

elif page=="Analytics":
    st.subheader("Campaign analytics")
    d,e=call("GET","/v1/admin/campaign-metrics")
    if d:
        st.json(d)
        for c in d.get("campaigns",[]):
            st.markdown(f"**{c.get('title',c.get('slug','Campaign'))}**")
    else:st.error(e)
    st.divider();st.subheader("Distribution analytics")
    d,e=call("GET","/v1/admin/distribution-metrics")
    if d:st.json(d)
    else:st.error(e)

else:
    st.subheader("PROJECT ORBIT")
    st.markdown("""Independent campaign distribution infrastructure.

**Mission:** Connect campaigns to digital publisher surfaces through structured delivery.

**Vision:** Build scalable infrastructure for campaigns and publishers.

Campaign, route, placement and analytics controls operate against the ORBIT API when available.""")

st.divider()
st.caption("PROJECT ORBIT · Dashboard")
