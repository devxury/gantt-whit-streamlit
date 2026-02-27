#app.py
import streamlit
import plotly.figure_factory
import pandas
from datetime import datetime

def load_task_dataframe_from_comma_separated_values():
    try:
        task_dataframe = pandas.read_csv("all_data.csv", index_col=0)
        task_dataframe['Start'] = pandas.to_datetime(task_dataframe['Start'])
        task_dataframe['Finish'] = pandas.to_datetime(task_dataframe['Finish'])
        return task_dataframe
    except FileNotFoundError:
        streamlit.warning("El archivo all_data.csv no existe.")
        return pandas.DataFrame(columns=["Task", "Start", "Finish", "Resource"])

def save_task_dataframe_to_comma_separated_values(task_dataframe):
    task_dataframe.to_csv("all_data.csv")

def synchronize_session_state_and_save_data():
    task_dataframe = pandas.DataFrame(streamlit.session_state.tasks_list)
    save_task_dataframe_to_comma_separated_values(task_dataframe)

def initialize_session_state():
    if "tasks_list" not in streamlit.session_state:
        initial_task_dataframe = load_task_dataframe_from_comma_separated_values()
        streamlit.session_state.tasks_list = initial_task_dataframe.to_dict(orient="records")

def render_gantt_chart():
    current_task_dataframe = pandas.DataFrame(streamlit.session_state.tasks_list)
    
    if current_task_dataframe.empty:
        return

    status_colors_dictionary = {
        'Not Started': 'rgb(220, 0, 0)',
        'Incomplete': 'rgb(255, 229, 41)',
        'Complete': 'rgb(0, 255, 100)'
    }

    gantt_figure = plotly.figure_factory.create_gantt(
        current_task_dataframe, 
        colors=status_colors_dictionary, 
        index_col='Resource', 
        show_colorbar=True,
        group_tasks=True, 
        showgrid_x=True, 
        showgrid_y=True
    )

    gantt_figure.update_xaxes(type='date', tickformat="%d-%m-%Y %H:%M")
    streamlit.plotly_chart(gantt_figure, use_container_width=True)

def render_add_new_task_form():
    with streamlit.form("add_new_task_form"):
        task_name_input = streamlit.text_input('Task')
        start_date_input = streamlit.date_input('Start date')
        start_time_input = streamlit.time_input('Start time')
        finish_date_input = streamlit.date_input('Finish date')
        finish_time_input = streamlit.time_input('Finish time')
        task_status_resource_input = streamlit.selectbox('Resource', ['Not Started', 'Incomplete', 'Complete'])

        form_is_submitted = streamlit.form_submit_button("Add Task")
        
        if form_is_submitted:
            if start_date_input and start_time_input and finish_date_input and finish_time_input:
                combined_start_datetime = datetime.combine(start_date_input, start_time_input)
                combined_finish_datetime = datetime.combine(finish_date_input, finish_time_input)
                
                new_task_dictionary = {
                    "Task": task_name_input,
                    "Start": combined_start_datetime,
                    "Finish": combined_finish_datetime,
                    "Resource": task_status_resource_input
                }
                
                streamlit.session_state.tasks_list.append(new_task_dictionary)
                synchronize_session_state_and_save_data()  
                streamlit.rerun()
            else:
                streamlit.error("Por favor, completa todas las fechas y horas.")

def delete_task_from_session_state(task_index):
    del streamlit.session_state.tasks_list[task_index]
    synchronize_session_state_and_save_data()  
    streamlit.rerun()

def update_task_status_in_session_state(task_index, new_task_resource):
    streamlit.session_state.tasks_list[task_index]["Resource"] = new_task_resource
    synchronize_session_state_and_save_data()  
    streamlit.rerun()

def render_task_management_interface():
    streamlit.subheader("Eliminar Tareas o Cambiar Estado")
    
    for task_index, current_task in enumerate(streamlit.session_state.tasks_list):
        column_task_name, column_start_date, column_finish_date, column_status_selector, column_delete_button, column_update_button = streamlit.columns([2, 2, 2, 2, 1, 1])
        
        column_task_name.write(current_task['Task'])
        column_start_date.write(current_task['Start'])
        column_finish_date.write(current_task['Finish'])
        
        current_task_resource = current_task['Resource']
        selector_unique_key = f"status_selector_{task_index}"
        
        possible_statuses_list = ['Not Started', 'Incomplete', 'Complete']
        current_status_index = possible_statuses_list.index(current_task_resource)
        
        new_task_resource = column_status_selector.selectbox(
            "Estado", 
            possible_statuses_list, 
            index=current_status_index, 
            key=selector_unique_key
        )
        
        delete_button_is_clicked = column_delete_button.button("Eliminar", key=f"delete_button_{task_index}")
        
        if delete_button_is_clicked:
            delete_task_from_session_state(task_index)
        else:
            update_button_is_clicked = column_update_button.button("actualizar", key=f"update_button_{task_index}")
            if update_button_is_clicked and new_task_resource != current_task_resource:
                update_task_status_in_session_state(task_index, new_task_resource)

def main_application_execution():
    initialize_session_state()
    
    current_session_dataframe = pandas.DataFrame(streamlit.session_state.tasks_list)
    streamlit.dataframe(current_session_dataframe)
    
    render_gantt_chart()
    render_add_new_task_form()
    render_task_management_interface()

if __name__ == "__main__":
    main_application_execution()