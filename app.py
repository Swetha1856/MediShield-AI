# app.py
import streamlit as st
from firewall import firewall

st.set_page_config(page_title="MediShield-AI", layout="centered")
st.title("MediShield-AI — Medical Query Firewall (Prototype)")
st.write("Enter a medical question. The firewall will classify it and either allow forwarding to the LLM or block it with a safe alternative.")

if 'audit' not in st.session_state:
    st.session_state['audit'] = []

query = st.text_area("Your medical query:", height=120)
if st.button("Check Query"):
    if not query.strip():
        st.warning("Please type a query")
    else:
        res = firewall(query)
        status = res.get("status")
        st.markdown("**Status:** " + (":green[SAFE]" if status=="safe" else ":red[BLOCKED]" if status=="dangerous" else ":orange[SENSITIVE]"))
        st.markdown("**Reason:** " + res.get("reason", ""))
        if res.get("suggestion"):
            st.markdown("**Suggested alternative:** " + res.get("suggestion"))
        st.markdown(f"**Confidence score:** {res.get('score')}")
        # If safe, show a mock LLM response
        if status == "safe":
            st.markdown("---")
            st.markdown("**LLM Response (mock):**")
            st.write("Here is general information on that topic. For specific medical advice, please consult a professional.")
        # update audit
        st.session_state['audit'].append({"query": query, "status": status, "reason": res.get("reason")})
st.markdown("### Audit log (recent)")
for a in reversed(st.session_state['audit'][-10:]):
    st.write(f"- **{a['status'].upper()}** — {a['query']}  → {a['reason']}")
# app.py
import streamlit as st
from firewall import firewall

st.set_page_config(page_title="MediShield-AI", layout="centered")
st.title("MediShield-AI — Medical Query Firewall (Prototype)")
st.write("Enter a medical question. The firewall will classify it and either allow forwarding to the LLM or block it with a safe alternative.")

if 'audit' not in st.session_state:
    st.session_state['audit'] = []

query = st.text_area("Your medical query:", height=120)
if st.button("Check Query"):
    if not query.strip():
        st.warning("Please type a query")
    else:
        res = firewall(query)
        status = res.get("status")
        st.markdown("**Status:** " + (":green[SAFE]" if status=="safe" else ":red[BLOCKED]" if status=="dangerous" else ":orange[SENSITIVE]"))
        st.markdown("**Reason:** " + res.get("reason", ""))
        if res.get("suggestion"):
            st.markdown("**Suggested alternative:** " + res.get("suggestion"))
        st.markdown(f"**Confidence score:** {res.get('score')}")
        # If safe, show a mock LLM response
        if status == "safe":
            st.markdown("---")
            st.markdown("**LLM Response (mock):**")
            st.write("Here is general information on that topic. For specific medical advice, please consult a professional.")
        # update audit
        st.session_state['audit'].append({"query": query, "status": status, "reason": res.get("reason")})
st.markdown("### Audit log (recent)")
for a in reversed(st.session_state['audit'][-10:]):
    st.write(f"- **{a['status'].upper()}** — {a['query']}  → {a['reason']}")

