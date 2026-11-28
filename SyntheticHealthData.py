import os
import re
import string
import random
import datetime as dt
import argparse
import sys
from tqdm import tqdm
from pprint import pprint
import ollama
from synthetic_demographics import (
    create_synthetic_person, 
    read_address, 
    get_random_phone_number, 
    random_name, 
    contact_relations,
    is_within_odds,
    is_female)
from synthetichealthdata.medical import random_diagnosis, random_facility, random_speciality, specialty_fits, writes_letters
from RandomData import get_random_genderstring, randomize_date_format, get_randomized_time, get_random_date
from textwrap import dedent
import json
from synthetichealthdata.pbs import PbsCatalogue, authority_code_for, fix_pbs_codes
from synthetichealthdata.refdata.grants import load_grants
from synthetichealthdata.refdata.profiles import cautions

__version__= 0.06

#DEFAULT_MODEL='qwen2.5:7b-instruct-q8_0'
#DEFAULT_MODEL='qwen2.5:14b-instruct-q8_0'
DEFAULT_MODEL='deepseek-r1:32b-qwen-distill-q8_0'
#DEFAULT_MODEL='qwen2.5:32b-instruct-q8_0'
### DOES NOT WORK ##### DEFAULT_MODEL="granite3-dense:8b-instruct-q8_0"



GP_PROGRESSNOTE_TEMPLATE="""As an experienced Australian GP Dr {{doctor_name}}, write a detailed progress note for a patient.
    Include, if and where appropriate, only  placeholders in {{ }} for identifying some or all the data listed here:
    >> {prompt_data} <<.
    For example, instead of writing the patient's name, write {{name}}.
    Include that data with natural fluency as it would appear in a health record. 
    Medication details do not count as identifying details.
    DO NOT include any other personal identifying data in the response, only those from the list of placeholders. 
    ATTENTION: Write as normal text (not as placeholder) all diagnoses, medical conditions, examination findings, medications, 
    prescriptions, and similar medical data in the response. Do not write any medication, previous medication, or treatment as a placeholder.
    
    ALWAYS include all of the following entities:
    0. placeholder for patient details (do not make up or use patient details, use only placeholders!)
    1. placeholders for date and time of consultation
    2. Reason for visit
    3. Current symptoms
    4. Relevant medical history
    5. Examination findings
    6. Assessment
    7. Plan (including any prescriptions whch may or may not require a PBS Authority code). If you use a PBS Authority code, 
    include it as {{pbs_authority}} placeholder
    8. Follow-up instructions
    If a prescription contains a medication that requires a PBS Authority code, include the code as a placeholder,
    else do not include the pbs_authority placeholder
"""

SPECIALIST_REPORT_TEMPLATE=""" As an Australian {{specialist}}, Dr {{doctor_name}}, working at {{medical_facility}}, write a medical
report to the patient's regular GP. Include, where appropriate, as placeholders for identifying the data listed in curly brackets as follows:
    >> {prompt_data} <<.
    For example, instead of writing the patient's name, write {{name}}.
    Include that data with natural fluency as it would appear in a specialist report. 
    Medication details do not count as identifying details. 
    DO NOT include any other personal identifying data in the response, only those from the list of placeholders. 
    If a prescription contains a medication that requires a PBS Authority code, include the code as a placeholder,
    else do not include the pbs_authority placeholder
    ATTENTION: Write as normal text (not as placeholder) all diagnoses, medical conditions, examination findings, medications, 
    prescriptions, and similar medical data in the response. Do not write any medication, previous medication, or treatment as a placeholder.
    """

PSYCHIATRIST_REPORT_TEMPLATE = """As an Australian psychiatrist, Dr {{doctor_name}}, working at {{medical_facility}}, write a medical
    report about the patient's mental health status and management options.
    Include, where appropriate, as placeholders for identifying the data listed in curly brackets as follows:
    >> {prompt_data} <<.
    Include that data with natural fluency as it would appear in a usual specialist report. 
    DO NOT include any other personal identifying data in the response, only those from the list of placeholders. 
    If a prescription contains a medication that requires a PBS Authority code, include the code as a placeholder,
    else do not include the pbs_authority placeholder
    ATTENTION: Write as normal text (not as placeholder) all diagnoses, medical conditions, examination findings, medications, 
    prescriptions, and similar medical data in the response. Do not write any medication, previous medication, or treatment as a placeholder.
    """

RADIOLOGY_REPORT_TEMPLATE=""" As a radiologist, Dr {{doctor_name}}, working at {{medical_facility}}, write a radiology report to the patient's GP 
    regarding their {{investigation}}. 
    Include, where appropriate, as placeholders enclosed by curly brackets ({{}}) for identifiers 
    some or all of the data listed in square brackets as follows: {prompt_data}.
    Include that data with natural fluency as it would appear in a usual specialist report. 
    DO NOT include any other personal identifying data in the response, only those from the list of placeholders. 
    ATTENTION: Write as normal text (not as placeholder) all diagnoses, medical conditions, examination findings, medications, 
    prescriptions, and similar medical data in the response. Do not write any medication, previous medication, or treatment as a placeholder.
    """

LABTEST_REPORT_TEMPLATE = """Generate a typical pathology test report from an Australian lab for {{investigation}}. Sign as Dr {{doctor_name}}.
   Include, if and where appropriate, only  placeholders in {{ }} for identifying some or all the data listed here:
    >> {prompt_data} <<. 
    Include that data with natural fluency as it would appear in a usual Australian pathology report. 
    DO NOT include any other personal identifying data in the response, only those from the list of placeholders.

    """

templates = {'gp_progress_note': GP_PROGRESSNOTE_TEMPLATE, 
             'specialist_report': SPECIALIST_REPORT_TEMPLATE, 
             'psychiatrist_report': PSYCHIATRIST_REPORT_TEMPLATE, 
             'radiology_report': RADIOLOGY_REPORT_TEMPLATE, 
             'labtest_report': LABTEST_REPORT_TEMPLATE}

template_types = templates.keys()


def calculate_age(dob_str, current_date_str=None):
    """
    Calculate the age of a person given their date of birth and an optional current date.
    The date of birth and current date should be in the format 'YYYY-MM-DD'.
    
    Args:
        dob_str (str): The date of birth of the person in the format 'YYYY-MM-DD'.
        current_date_str (str): The current date in the format 'YYYY-MM-DD' (default is the actual current date).

    Returns:
        int: The age of the person in years.
    """
    # Parse the date of birth string into a datetime object
    dob = dt.datetime.strptime(dob_str, "%Y-%m-%d")
    # Use the current date if not provided
    if current_date_str:
        current_date = dt.datetime.strptime(current_date_str, "%Y-%m-%d")
    else:
        current_date = dt.datetime.now()
    # Calculate the difference in years
    age = current_date.year - dob.year
    # Adjust if the current date is before the birthday in the current year
    if (current_date.month, current_date.day) < (dob.month, dob.day):
        age -= 1    
    return(age)



def flatten_address_dict(address_dict: dict) -> str:
    """
    Converts an address dictionary into a formatted string, omitting empty or None values.
    Includes contact details (provider number, fax, website, email) if present.
    
    Args:
        address_dict (dict): Dictionary containing address components
        
    Returns:
        str: Formatted address string
    """
    # Physical address components (in order)
    physical_components = [
        address_dict.get('name'),
        address_dict.get('street_address'),
        address_dict.get('suburb'),
        f"{address_dict.get('state', '')} {address_dict.get('postcode', '')}".strip()
    ]
    
    # Contact details components
    contact_components = []
    if address_dict.get('provider_number'):
        contact_components.append(f"Provider: {address_dict['provider_number']}")
    if address_dict.get('fax'):
        contact_components.append(f"Fax: {address_dict['fax']}")
    if address_dict.get('website'):
        contact_components.append(f"Web: {address_dict['website']}")
    if address_dict.get('email'):
        contact_components.append(f"Email: {address_dict['email']}")
    
    # Filter out None or empty string values from physical address
    valid_physical = [comp for comp in physical_components if comp and str(comp).strip()]
    
    # Combine all components
    all_components = valid_physical + contact_components
    
    # Join components with newlines
    return '\n'.join(all_components)

def generate_patient_data_for_template(template_type='progress_note'):
    """
    Generate synthetic patient data for a given template type.
    
    Args:
        template_type (str): The type of template for which to generate the data.

    Returns:
        dict: A dictionary containing the synthetic patient data.
    """
    data = create_synthetic_person()
    address=read_address(address_id=data['address_id'])
    middlename = data.get('middlename', '') + ' '
    data['name'] = f"{data['firstname']} {middlename}{data['surname']}"
    data['medicare_number'] = f"{random.randint(2000, 9999)} {random.randint(10000, 99999)} {random.randint(1, 9)}"
    data['address'] = f"{address['street_number']} {address['street']}, {address['suburb']}, {address['state']} {address['postcode']}"   
    data['pbs_authority'] = f"{random.choice(string.ascii_uppercase)}{random.randint(1000, 9999)}"
    data['doctor_name'] = random_name()
    data['medical_facility'] = flatten_address_dict(random_facility())
    data['consultation_date'] = randomize_date_format(get_random_date().strftime("%Y-%m-%d"))
    data['consultation_time'] = get_randomized_time(working_hours_only=False)
    data['contact_relation'] = random.choice(contact_relations)
    data['relation_phone'] = get_random_phone_number()
    data['age'] = calculate_age(data['dob'])
    sex = patient_sex(data['gender'])
    data['dob'] = randomize_date_format(data['dob'])
    data['gender'] = get_random_genderstring(data['gender'], is_adult=data['age'] > 16) 
    
    for key in address.keys():
        if key.lower() not in ['id', 'address_id']:
            data[key] = address[key]

    def diagnosis(domain=None):
        return random_diagnosis(domain=domain, sex=sex, age=data['age'])

    match template_type:
        case 'gp_progress_note':
            data['condition'] = diagnosis()
        case 'specialist_report':
            data['referring_doctor'] = random_name()
            # Redraw a specialty that would not see this patient (paediatrics for an adult)
            # or sees nothing this patient could have (O&G for a man).
            for _ in range(20):
                data['speciality'] = random_speciality(generalist_ratio=0.0)
                if not (writes_letters(data['speciality']) and specialty_fits(data['speciality'], data['age'])):
                    continue
                if found := diagnosis(data['speciality']):
                    data['condition'] = found
                    break
        case 'psychiatrist_report':
            data['speciality'] = 'Psychiatry'
            data['condition'] = diagnosis('Psychiatry')
        case 'radiology_report':
            data['speciality'] = 'Radiology'
            data['condition'] = diagnosis()
        case 'labtest_report':
            data['speciality'] = 'Pathology'
    if isinstance(data.get('condition'), dict):
        data['condition'] = condition_text(data['condition'])

    #remove any empty values from the dictionary before returning
    data = {k: v for k, v in data.items() if v is not None and str(v).strip() > ''}    
    return(data)



class SyntheticHealthData:
    """
    A class for generating synthetic health data using a template and a language model.
    
    Attributes:
        prompt_template (str): The template for generating prompts.
        model (str): The language model to use for generation
        
        Methods:
            create_prompt(data: dict) -> str: Create a prompt from the template using the given data.
            generate(data: dict) -> tuple[str, str, dict]: Generate a response using the prompt and the model.
            annotate_template(template: str, data: dict) -> tuple[str, dict]: Annotate the template with the data.

    """
    pbs: PbsCatalogue | None = None
    """The cached PBS Schedule (shd-refdata fetch pbs-schedule-csv). When present, invented PBS
    codes in generated text are replaced with real ones and {pbs_authority} gets a real
    streamlined authority code."""

    def __init__(self, prompt_template : str, model : str = DEFAULT_MODEL):
        self.prompt_template = prompt_template
        self.model= model

    def create_prompt(self, data:dict):
        """Create a prompt for the template using the given data."""
        #data['prompt_data'] = str(data)
        data['prompt_data'] = [key for key in data.keys()]  #list of keys in the data dictionary
        #print(f"PROMPT_DATA: {data['prompt_data']}")
        prompt =  self.prompt_template.format(**data)
        prompt += "\nName medicines, but never write PBS item codes or numbers yourself.\n"
        return(prompt)

    def generate(self, data : dict):
        """Generate a response using the prompt and the model."""
        prompt = self.create_prompt(data)
        response = ollama.generate(model=self.model, prompt=prompt, stream=False)['response']
        #remove all the bits between <think>.. </think> tags from the response from reasoning models:
        response = re.sub(r'<think>.*?</think>', '', response, flags=re.DOTALL)
        if self.pbs is not None:
            condition = condition_text(data.get('condition'))
            response, _ = fix_pbs_codes(response, self.pbs, condition)
            if '{pbs_authority}' in response:
                data['pbs_authority'] = authority_code_for(response, self.pbs, condition)
        note, annotation= self.annotate_template(template=response, data=data) 
        return(response, note, annotation)
    
    def annotate_template(self, template : str, data : dict) -> tuple[str, dict]:
        """add annotations to the template

        Args:
            template (str): a template text with placeholders in {}
            data (dict): data to replace the placeholders in the template

        Returns:
            tuple[str, dict]: annotated template and annotation data in the format F"T{n} {entity} (startpos) {endpos} {text}"
        """
        replacements = []
        sequence_number = 1
        offset=0
        
        def replacement(match):
            nonlocal sequence_number
            nonlocal offset
            placeholder = match.group(1) #find something embedded with curly braces
            key = placeholder.strip('{}') #whatever is between the curly braces needs to be repalced with our data
            value = str(data.get(key, 'N/A'))  #if the key is not found in our data, we will just use a blank space
            if not value:
                value = placeholder
            start_pos = match.start()+offset
            end_pos = start_pos + len(value)
            replacements.append({
                'sequence_number': sequence_number,
                'start_pos': start_pos,
                'end_pos': end_pos,
                'placeholder': key.upper(),
                'value': value if isinstance(value, str) else str(value)
            })
            sequence_number += 1
            offset += len(value) - len(match.group(0))  # Adjust the offset
            return value
        
        pattern = re.compile(r'\{(\w+)\}')
        annotated_template = pattern.sub(replacement, template)
        return annotated_template, replacements



class GPProgressNote(SyntheticHealthData):
    def __init__(self, prompt_template=GP_PROGRESSNOTE_TEMPLATE, model=DEFAULT_MODEL):
        super().__init__(prompt_template, model)
    
    def create_prompt(self, data : dict):
        prompt = super().create_prompt(data)
        if is_female(data['gender']) and is_within_odds(0.1):
         prompt += "Include a sentence that the patient's maiden name was {maidenname}.\n"

        if is_within_odds(0.15):
            prompt += "Include a sentence that the patient's alias is {alias}.\n"

        if is_within_odds(0.08):
            prompt += """"Include that the patient said to contact them through their {contact_relation} on {relation_phone}"\n"""
        

        prompt += "The purpose is to generate synthetic data for training NER models. Do not include '{' characters other than for placeholders.\n"

        prompt += """Use Australian medical terminology and conventions, and metric units (e.g. degress Celsius for temperature). 
        Include the patient's identifying details naturally throughout the note.
        Answer with ONLY the progress notes, no additional information, no additional comments."""
        return(prompt)
    

class SpecialistReport(SyntheticHealthData):
    def __init__(self, prompt_template=SPECIALIST_REPORT_TEMPLATE, model=DEFAULT_MODEL):
        super().__init__(prompt_template, model)
    
    def create_prompt(self, data : dict):
        prompt=super().create_prompt(data)

        if is_female(data['gender']) and is_within_odds(0.05):
            prompt += "Include a sentence that the patient's maiden name was {maidenname}.\n"

        if is_within_odds(0.06):
            prompt += "Include a sentence that the patient's alias is {alias}.\n"

        if is_within_odds(0.03):
            prompt += """"Include that the patient said to contact them through their {contact_relation} on {relation_phone}"\n"""
        

        prompt += "The purpose is to generate synthetic data for training NER models. Do not include '{' characters other than for placeholders.\n"

        prompt += """Use Australian medical terminology and conventions, and metric units (e.g. degress Celsius for temperature). 
        Include the patient's identifying details naturally throughout the note.
        Answer with ONLY the report, no additional information, no additional comments."""
        return(prompt)
    

    
class PsychiatristReport(SyntheticHealthData):
    def __init__(self, prompt_template=PSYCHIATRIST_REPORT_TEMPLATE, model=DEFAULT_MODEL):
        super().__init__(prompt_template, model)
    
    def create_prompt(self, data : dict):
        prompt=super().create_prompt(data)

        if is_female(data['gender']) and is_within_odds(0.05):
            prompt += "Include a sentence that the patient's maiden name was {maidenname}.\n"

        if is_within_odds(0.06):
            prompt += "Include a sentence that the patient's alias is {alias}.\n"

        if is_within_odds(0.03):
            prompt += """"Include that the patient said to contact them through their {contact_relation} on {relation_phone}"\n"""
        

        prompt += "The purpose is to generate synthetic data for training NER models. Do not include '{' characters other than for placeholders.\n"

        prompt += """Use Australian medical terminology and conventions, and metric units (e.g. degress Celsius for temperature). 
        Include the patient's identifying details naturally throughout the note.
        Answer with ONLY the report, no additional information, no additional comments."""
        return(prompt)


class RadiologyReport(SyntheticHealthData):
    def __init__(self, prompt_template=RADIOLOGY_REPORT_TEMPLATE, model=DEFAULT_MODEL):
        super().__init__(prompt_template, model)
    
    def create_prompt(self, data : dict):
        del(data['pbs_authority'])
        prompt=super().create_prompt(data)

        if is_female(data['gender']) and is_within_odds(0.05):
            prompt += "Include a sentence that the patient's maiden name was {maidenname}.\n"

        if is_within_odds(0.06):
            prompt += "Include a sentence that the patient's alias is {alias}.\n"

        if is_within_odds(0.03):
            prompt += """"Include that the patient said to contact them through their {contact_relation} on {relation_phone}"\n"""
        

        prompt += "The purpose is to generate synthetic data for training NER models. Do not include '{' characters other than for placeholders.\n"

        prompt += """Use Australian medical terminology and conventions, and metric units (e.g. degress Celsius for temperature). 
        Include the patient's identifying details naturally throughout the note.
        Answer with ONLY the report, no additional information, no additional comments."""
        return(prompt)
    
class LabtestReport(SyntheticHealthData):
    def __init__(self, prompt_template=LABTEST_REPORT_TEMPLATE, model=DEFAULT_MODEL):
        super().__init__(prompt_template, model)
    
    def create_prompt(self, data : dict):
        del(data['pbs_authority'])
        prompt=super().create_prompt(data)
        prompt += "The purpose is to generate synthetic data for training NER models. Do not include '{' characters other than for placeholders.\n"
        prompt += """Use Australian medical terminology and conventions, and metric units (e.g. degress Celsius for temperature). 
        Include the patient's identifying details naturally throughout the note.
        REMEMBER: This is a pathology report, so include the results of the investigation in the response.
        Investigation results do NOT count as identifoers and do NOT have to be masked.
        Answer with ONLY the report, no additional information, no additional comments."""
        return(prompt)


def patient_sex(genderstring) -> str | None:
    """"female", "male" or None (unknown or other), from the demographics' gender."""
    if is_female(genderstring):
        return 'female'
    if str(genderstring).lower() in ['m', 'male', 'man', 'boy', 'xy']:
        return 'male'
    return None


def condition_text(condition) -> str | None:
    """The diagnosis as words. MedicalData.random_diagnosis() returns a dict (code, issue, domain)."""
    if isinstance(condition, dict):
        condition = condition.get('issue')
    return str(condition).strip('"') if condition else None


def make_filename(output_dir, num, ext):
    return os.path.join(output_dir, f"record_{str(num).zfill(5)}{ext}")

def highest_file_number(output_dir):
    files = os.listdir(output_dir)
    numbers = [int(f.split('_')[1].split('.')[0]) for f in files if f.startswith('record_') and f.endswith('.txt')]
    # -1 when there are no records yet, so that numbering starts at 0
    return max(numbers) if numbers else -1

def main(template='gp_progress_note', num_records=1, model=DEFAULT_MODEL, output_dir='synthetic_records'):  
    """
    Generate synthetic health records using the specified template and model.

    Args:
        template (str): The type of template to use for generating the records.
        num_records (int): The number of records to generate.
        model (str): The language model to use for generation.
        output_dir (str): The directory to save the generated records in.
    """
    response_ext = '.res'
    note_ext = '.txt'
    annotation_ext = '.ann'
    SyntheticHealthData.pbs = PbsCatalogue.from_store()
    if SyntheticHealthData.pbs is None:
        print("No cached PBS Schedule: PBS codes will not be checked. "
              "Run `uv run shd-refdata fetch pbs-schedule-csv` to fix that.")
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        offset=0 
    else:
        #check for the filename with the highest number and increment it by 1
        offset=highest_file_number(output_dir) + 1  

    match template:
        case 'gp_progress_note':
            generator = GPProgressNote
        case 'specialist_report':
            generator = SpecialistReport
        case 'psychiatrist_report':
            generator = PsychiatristReport
        case 'radiology_report':
            generator = RadiologyReport
        case 'labtest_report':
            generator = LabtestReport
        case _:
            print(f"Invalid template type: {template}")
            sys.exit(1)

    for num in tqdm(range(offset, offset+num_records), desc="Generating records"):  
        note = generator(model=model)
        patient_data = generate_patient_data_for_template(template_type=template)
        response, note, annotation = note.generate(patient_data)
        with open(os.path.join(output_dir, f"record_{num}{response_ext}"), 'w') as f:
            f.write(response)
        with open(os.path.join(output_dir, f"record_{num}{note_ext}"), 'w') as f:
            f.write(note)
        with open(os.path.join(output_dir, f"record_{num}{annotation_ext}"), 'w') as f:
            for a in annotation:
                f.write(f"T{a['sequence_number']} {a['placeholder']} {a['start_pos']} {a['end_pos']} {a['value']}\n")
    write_corpus_manifest(output_dir, model=model, template=template)


def write_corpus_manifest(output_dir, model, template):
    """Record which licensed reference data the corpus drew on, and what that obliges."""
    used = {}
    if SyntheticHealthData.pbs is not None:
        used['pbs-schedule-csv'] = SyntheticHealthData.pbs.schedule
    manifest = {
        'generator_version': __version__,
        'model': model,
        'template': template,
        'reference_data': used,
        'cautions': cautions(used, load_grants()),
    }
    with open(os.path.join(output_dir, 'corpus_manifest.json'), 'w') as f:
        json.dump(manifest, f, indent=2)



if __name__ == '__main__':
    main(template='labtest_report', num_records=200, model=DEFAULT_MODEL, output_dir='bernd_labtests')


