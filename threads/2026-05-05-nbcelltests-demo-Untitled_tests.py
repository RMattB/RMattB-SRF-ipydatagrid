import unittest

class TestExtension(unittest.TestCase):
    
    def test_cell0(self):
        from mock import patch
        import pandas as pd
        with patch('cufflinks.datagen.lines') as mock:
            mock.return_value = pd.DataFrame({'1': 1, '2': 2}])
            # Cell {0} content
            import cufflinks as cf
            df = cf.datagen.lines()
    
    def test_cell1(self):
        from mock import patch
        import pandas as pd
        with patch('cufflinks.datagen.lines') as mock:
            mock.return_value = pd.DataFrame({'1': 1, '2': 2}])
            # Cell {0} content
            import cufflinks as cf
            df = cf.datagen.lines()
            
            # Cell {1} content
            
            df.head()
            
            assert df.equals(pd.DataFrame([{'1': 1, '2': 2}]))
    
    def test_cell2(self):
        from mock import patch
        import pandas as pd
        with patch('cufflinks.datagen.lines') as mock:
            mock.return_value = pd.DataFrame({'1': 1, '2': 2}])
            # Cell {0} content
            import cufflinks as cf
            df = cf.datagen.lines()
            
            # Cell {1} content
            
            df.head()
            
            assert df.equals(pd.DataFrame([{'1': 1, '2': 2}]))
    
    def test_cell3(self):
        from mock import patch
        import pandas as pd
        with patch('cufflinks.datagen.lines') as mock:
            mock.return_value = pd.DataFrame({'1': 1, '2': 2}])
            # Cell {0} content
            import cufflinks as cf
            df = cf.datagen.lines()
            
            # Cell {1} content
            
            df.head()
            
            assert df.equals(pd.DataFrame([{'1': 1, '2': 2}]))
            with patch('pandas.DataFrame.head') as mock:
                # Cell {3} content
                
                df.head()
