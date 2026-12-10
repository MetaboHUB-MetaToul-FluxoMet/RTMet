import streamlit as st
import tkinter as tk
from tkinter import filedialog
import os
from pathlib import Path
import shutil
import pandas as pd
import configparser
import subprocess


############
# FUNCTION #
############

def get_user_db_dir():
    """ 
    Open a file dialog to select a user database directory.
    """
    # Set up tkinter
    root = tk.Tk()
    root.withdraw()

    # Make folder picker dialog appear on top of other windows
    root.wm_attributes('-topmost', 1)

    user_db_dir = filedialog.askopenfilename(master = root,
                                                    title = "Select your file",
                                                    filetypes=[("TSV files", "*.tsv")])
    root.destroy()
    
    if user_db_dir:
        st.session_state["user_db_path"] = Path(user_db_dir)

# def refresh_folder_list():
#     for root, dirs, _ in os.walk("/home/"):
#         if "cylc-run" in dirs:
#             if "bioreactor-workflow" in os.listdir(f"{root}/cylc-run"):
#                 st.session_state.cylc_workflow_path = f"{root}/cylc-run/bioreactor-workflow"
#                 st.session_state.all_folder = os.listdir(f"{root}/cylc-run/bioreactor-workflow")
#                 # Remove the "_cylc-install" folder if it exists (directory containing a source symlink to the source directory)
#                 st.session_state.all_folder.remove("_cylc-install")
#                 break
#     return st.session_state.all_folder

def replace_in_config_file(old_value, new_value):
    """
    Overwrites a value in the 'rose-suite.conf' configuration file.

    :param file_path: Path to the configuration file
    :param old_value: The string to be replaced
    :param new_value: The string to replace with
    """
    # Read the current content of the configuration file
    # Replace the old value with the new value
    with open( f"{st.session_state.cylc_workflow_path}/rose-suite.conf", 'r') as file:
        content = file.read()
    content = content.replace(old_value, new_value)

    # Write the modified content back to the configuration file
    with open( f"{st.session_state.cylc_workflow_path}/rose-suite.conf", 'w') as file:
        content = content.replace(old_value, new_value)
        file.write(content)
   
########
# MAIN #
########

st.set_page_config(page_title=f"RT-MET", layout="centered")
st.title(f"Welcome")
st.space("small")

# Storing the path to the ‘cylc-run’ workflow
if "cylc_workflow_path" not in st.session_state:
    st.session_state.cylc_workflow_path = ""

# Storing the list of folders in the ‘cylc-run’ workflow
if "all_folder" not in st.session_state:
    st.session_state.all_folder = []

# Searching for the ‘cylc-run’ workflow in the home directory
for root, _, _ in os.walk("/home/"):
    workflow_path = os.path.join(root, "cylc-run", "bioreactor-workflow")
    if os.path.isdir(workflow_path):
        st.session_state.cylc_workflow_path = Path(workflow_path)
        st.session_state.all_folder = [folder for folder in os.listdir(workflow_path) if folder != "_cylc-install"]
        break   


st.selectbox("Select a folder:", 
    options=st.session_state.all_folder,
    key="folder_choice_selectbox",
    index=None,
    persist_state="session")

# Settings configuration and database
with st.container(border=True):

    st.subheader("Parameters configuration")

    # Update the workflow path and read the configuration file
    if st.session_state.folder_choice_selectbox:
        st.session_state.cylc_workflow_path = os.path.join(f"{st.session_state.cylc_workflow_path}", f"{st.session_state.folder_choice_selectbox}")
        config = configparser.ConfigParser(allow_unnamed_section=True)
        config.read(f"{st.session_state.cylc_workflow_path}/rose-suite.conf")

    # Set the ppm tolerance from the configuration file if a folder is selected
    st.session_state.ppm_tol = config["template variables"]["cfg__ppm_tol"] if st.session_state.folder_choice_selectbox else None

    ppm_tol = st.text_input("ppm tolerance",
                            value=st.session_state.ppm_tol,
                            disabled= True if not st.session_state.get("folder_choice_selectbox") else False,
                            )

    if ppm_tol != st.session_state.ppm_tol:
        st.session_state.ppm_tol = ppm_tol                        

    
    # DATABASE SECTION
    st.subheader("Database")

    if "db_path" not in st.session_state:
        st.session_state.db_path = None

    # Useful if the user already selected a database in a previous session
    for file in Path(st.session_state.cylc_workflow_path).joinpath("config").rglob("*"):
        if file.is_file():
            st.session_state.db_path = file

    # input_db_button = st.button(
    #         label="Load a database",
    #         disabled= True if not st.session_state.get("folder_choice_selectbox") else False,
    #         on_click=get_user_db_dir)

    if not "input_db" in st.session_state:
        st.session_state["input_db"] = None
    
    input_db = st.file_uploader(
        label="Load a database",
        type=["tsv"],
        disabled= True if not st.session_state.get("folder_choice_selectbox") else False,
        )

    if input_db is not None:
        st.session_state["input_db"] = input_db

    if st.session_state.db_path or st.session_state["input_db"]:
        st.session_state["database_df"] = pd.read_csv(st.session_state["input_db"] if st.session_state["input_db"] else st.session_state["db_path"], sep="\t", index_col=False)
        
    # if st.session_state["user_db_path"]:
        # st.session_state["database_df"] = pd.read_csv(st.session_state["user_db_path"], sep="\t")
    if st.session_state.get("database_df") is not None:
        st.dataframe(st.session_state["database_df"],
                        key="database_df",
                        hide_index=True)

        col_mz, col_precursor_name = st.columns(2)

        with col_mz:
            st.session_state.col_num_mz = config["template variables"]["cfg__mz_column_index"] 
            col_num_mz = st.text_input("Enter the column number for m/z",
                        width=300,
                        value=st.session_state.col_num_mz,)
                        # persist_state="session")
            
            if col_num_mz != st.session_state.col_num_mz:
                st.session_state.col_num_mz = col_num_mz

        with col_precursor_name:
            st.session_state.col_num_precursor = config["template variables"]["cfg__metabolite_name_column_index"] 
            col_num_precursor = st.text_input("Enter the column number for the precursor name",
                                    width=300,
                                    value=st.session_state.col_num_precursor,)
                                    # persist_state="session")
            
            if col_num_precursor != st.session_state.col_num_precursor:
                st.session_state.col_num_precursor = col_num_precursor


launch_workflow, visualize_workflow = st.columns(2)
with launch_workflow:
    start_workflow = st.button("Start workflow", 
                                key="start_workflow",
                                disabled= True if not st.session_state.get("folder_choice_selectbox") else False)

with visualize_workflow:
    cylc_gui = st.link_button("Visualize workflow",
                              "x")
    
if st.session_state.start_workflow:
    st.session_state.db_path = Path(st.session_state.cylc_workflow_path).joinpath("config", st.session_state.input_db.name)
    st.session_state.database_df.to_csv(st.session_state.db_path, sep="\t", index=False)
    
    replace_in_config_file(
        f"cfg__ppm_tol={config['template variables']['cfg__ppm_tol']}",
        f"cfg__ppm_tol={st.session_state.ppm_tol}")
        
    replace_in_config_file(
        f"cfg__database_path={config['template variables']['cfg__database_path']}",
        f"cfg__database_path='{st.session_state.db_path}'")

    # useful for the annotation
    replace_in_config_file(
            f"cfg__database_name={config['template variables']['cfg__database_name']}",
            f"cfg__database_name='{st.session_state.input_db.name}'")
    
    replace_in_config_file(
        f"cfg__mz_column_index={config['template variables']['cfg__mz_column_index']}",
        f"cfg__mz_column_index={st.session_state.col_num_mz}")
    
    replace_in_config_file(
        f"cfg__metabolite_name_column_index={config['template variables']['cfg__metabolite_name_column_index']}",
        f"cfg__metabolite_name_column_index={st.session_state.col_num_precursor}")

    # subprocess.Popen(["cylc", "play", f"bioreactor-workflow/{st.session_state.folder_choice_selectbox}"])


st.write(st.session_state)
#####################################################################################   
#     os.remove(f"{st.session_state.cylc_workflow_path}/config/compounds_db.tsv")
#     os.rename(os.listdir(f"{st.session_state.cylc_workflow_path}/config/"), f"{st.session_state.cylc_workflow_path}/config/compounds_db.tsv")
# new_db.to_csv(f"{st.session_state.cylc_workflow_path}/config/compounds_db.tsv", 
#               sep="\t", 
#               index=False)

                         
# QUANTIFICATION SECTION
# with st.expander("Quantification"):
#     st.subheader("Quantification")
#     options_list = ["Yes", "No"]

#     calib_curve = st.radio("'Calibration points ?' ",
#                 options=options_list,
#                 index=1,
#                 horizontal=True,
#                 key="calib_curve",
#                 persist_state="session")

#     int_std_present = st.radio("Internal standard present ? ",
#                 options=options_list,
#                 index=1,
#                 horizontal=True,
#                 key="int_std_present",
#                 persist_state="session")  

    
#     options_met = st.session_state["database_df"].iloc[:, int(st.session_state["col_num_precursor"])-1].sort_values().to_list() 
    
#     if int_std_present == "Yes":
#         is_choice = st.selectbox("Select IS: ",
#                     options=options_met,
#                     index=0,
#                     key="is_selectbox",
#                     persist_state="session")
 
#     conc_is = st.radio("Is the concentration of the internal standard known ?",
#                 options=options_list,
#                 index=1,
#                 horizontal=True,
#                 key="conc_is",
#                 persist_state="session")
    
    # st.divider()

    # st.multiselect("Select metabolites to drop",
    #                options = options_met,
    #                key="met_multiselectbox",
    #                persist_state = "session")





