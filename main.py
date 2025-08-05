import json
import requests
import re

research_paper_mapping = {
  "abstract": ["semantic_scholar", "openalex", "crossref"],
  "authors": ["crossref", "semantic_scholar", "openalex"],
  "cff-version": ["github_cff", "software_heritage"],
  "commit": ["github_commits", "software_heritage"],
  "contact": ["github_owner", "gitlab_owner"],
  "date-released": ["crossref", "semantic_scholar"],
  "doi": ["crossref", "semantic_scholar", "openalex"],
  "identifiers": ["crossref", "openalex", "semantic_scholar"],
  "keywords": ["openalex", "semantic_scholar"],
  "license": ["github_license", "gitlab_license", "zenodo"],
  "license-url": ["github_license", "gitlab_license", "zenodo"],
  "message": ["github_cff", "gitlab_cff"],
  "preferred-citation": ["github_cff", "semantic_scholar"],
  "references": ["semantic_scholar_references", "opencitations", "crossref_references"],
  "repository": ["crossref_repository", "semantic_scholar_repository"],
  "repository-artifact": ["zenodo_artifact", "github_releases"],
  "repository-code": ["github_repo", "gitlab_repo", "software_heritage"],
  "title": ["crossref", "semantic_scholar", "dblp"],
  "type": ["crossref", "openalex"],
  "url": ["crossref", "semantic_scholar", "dblp"],
  "version": ["github_tags", "zenodo_version"]
}

def call_semantic_scholar(doi_or_title):
    url = f"https://api.semanticscholar.org/graph/v1/paper/{doi_or_title}?fields=title,abstract,authors"
    resp = requests.get(url)
    if resp.status_code == 200:
        return resp.json()
    return None

def call_openalex(doi):
    url = f"https://api.openalex.org/works/https://doi.org/{doi}"
    resp = requests.get(url)
    if resp.status_code == 200:
        return resp.json()
    return None

def call_crossref(doi):
    url = f"https://api.crossref.org/works/{doi}"
    resp = requests.get(url)
    if resp.status_code == 200:
        return resp.json()
    return None

# GitHub CFF, Zenodo, DBLP, etc. would have similar wrappers...


# ----------------
# Orchestrator
# ----------------
API_FUNCTIONS = {
    "semantic_scholar": call_semantic_scholar,
    "openalex": call_openalex,
    "crossref": call_crossref,
    # add "github_cff": call_github_cff, etc.
}

def get_field_data(field, query_value):
    """
    Get data for a given research paper field using the API mapping.
    :param field: The field name from research_paper_mapping
    :param query_value: DOI, title, or repo URL depending on API
    """
    if field not in research_paper_mapping:
        raise ValueError(f"Unknown field: {field}")
    
    for api_name in research_paper_mapping[field]:
        api_func = API_FUNCTIONS.get(api_name)
        if api_func is None:
            continue  # API not implemented yet
        
        print(f"Trying {api_name} for field '{field}'...")
        result = api_func(query_value)
        if result:
            print(f"✅ Data found using {api_name}")
            return result
    
    print(f"❌ No data found for field '{field}'")
    return None


def extract_title_from_bibtex(file_path):
    with open(file_path, "r") as f:
        content = f.read()
    
    match = re.search(r"(?m)^\s*title\s*=\s*\{(.+?)\}", content, re.IGNORECASE)
    if match:
        return match.group(1)
    return None


def get_metadata_from_crossref(title):
    url = "https://api.crossref.org/works"
    params = {"query.bibliographic": title, "rows": 1}
    resp = requests.get(url, params=params)
    resp.raise_for_status()
    data = resp.json()
    
    if data["message"]["items"]:
        item = data["message"]["items"][0]
        return {
            "doi": item.get("DOI"),
            "title": item.get("title", [None])[0],
            "authors": [
                {
                    "given": a.get("given"),
                    "family": a.get("family"),
                    "orcid": a.get("ORCID")
                }
                for a in item.get("author", [])
            ],
            "published": item.get("created", {}).get("date-time"),
            "publisher": item.get("publisher"),
            "abstract": item.get("abstract"),
            "url": item.get("URL")
        }
    return None


def preprocesing():
    
    with open("data/test_case_1/paper citations_schema.json") as file:
        data = json.load(file)
    
    for k, v in data.items():
        if isinstance(v, dict):
            print(f"{k}: {list(v.keys())}")
        else:
            print(f"{k}: (not a dict, type={type(v).__name__})")

        if k=="properties":
            print(data[k].keys())

    
    # with open("data/test_case_2/github_actions_schema.json") as file:
    #     data = json.load(file)
    #     print(data.keys())
    
    # Look at the properties id
    # with open("data/test_case_3/convert your resume to this schema.json") as file:
    #     data = json.load(file)
    #     print(data.keys())


def main_research_paper():
    preprocesing()
    # LLM to identify which keys can be extracted from crossref and which cant
    # Extract respective API data
    # Example usage
    bib_title = extract_title_from_bibtex("data/test_case_1/NIPS-2017-attention-is-all-you-need-Bibtex.txt")
    print("Title:", bib_title)
    metadata = get_metadata_from_crossref(bib_title)
    doi = metadata["doi"]
    print(call_crossref(doi))
    # print(call_openalex(doi))
    # print(call_semantic_scholar(doi))
    abstract_data = get_field_data("abstract", doi)


    # Generate remaining data


def main():
    main_research_paper()
    
if __name__=="__main__":
    main()